#!/usr/bin/env python3
import argparse
import json
import uuid
import os
from pprint import pprint
import warnings
import elasticsearch.helpers
import time
import ijson
import dateutil.parser as date_parser
import sys
import multiprocessing

from django.core.cache import cache
import django


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "grantnav.settings")
sys.path.append(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))

django.setup()

from grantnav.frontend.org_utils import new_ordered_names, new_org_ids, OrgNotFoundError # noqai


ES_INDEX = os.environ.get("ES_INDEX", "threesixtygiving")
ELASTICSEARCH_HOST = os.environ.get("ELASTICSEARCH_HOST", "localhost")

UNITED_KINGDOM_COUNTRIES = ["Wales", "Scotland", "Northern Ireland", "England"]
UNITED_KINGDOM_ISO_NM = "United Kingdom of Great Britain and Northern Ireland"


def initialise_org_cache():
    # Initialise organisation cache
    org_cache = {"funder": {}, "recipient": {}}

    def get_org(org_id, org_type):
        return org_cache[org_type][org_id]

    def cache_org_data(org_id, org_type, org):
        known_org_ids = new_org_ids(org)
        for known_org_id in known_org_ids:
            org_cache[org_type][known_org_id] = (new_ordered_names(org)[0], new_org_ids(org)[0])

    return get_org, cache_org_data


# Organisation cache access functions
get_org, cache_org_data = initialise_org_cache()


def maybe_create_index(index_name=ES_INDEX):
    """ Creates a new ES index based on value of ES_INDEX
    unless it already exists """
    es = elasticsearch.Elasticsearch(hosts=[ELASTICSEARCH_HOST])

    # Add the extra mapping info we want
    # (the rest will be auto inferred from the data we feed in)
    #
    # See issue #503 for why we do this for a non-standard field (Reference)
    # Fields must appear here to be indexed
    mappings = {
        "date_detection": False,
        "numeric_detection": False,
        "dynamic": False,

        "properties": {
            "dataType": {"type": "keyword"},
            "id": {"type": "keyword"},
            "filename": {"type": "keyword"},
            "title": {
                "type": "text", "analyzer": "english_with_folding"
            },
            "description": {
                "type": "text", "analyzer": "english_with_folding"
            },
            "currency": {"type": "keyword"},
            "Reference": {"type": "keyword"},
            "title_and_description": {"type": "text", "analyzer": "english_with_folding"},
            "amountAppliedFor": {"type": "double"},
            "amountAwarded": {"type": "double"},
            "amountDisbursed": {"type": "double"},
            "awardDate": {
                "type": "date",
                "ignore_malformed": True
            },
            "url": {"type": "keyword"},
            "plannedDates": {
                "properties": {
                    "startDate": {"type": "date"},
                    "endDate": {"type": "date"},
                    "duration": {"type": "long"}
                }
            },
            "actualDates": {
                "properties": {
                    "startDate": {"type": "date"},
                    "endDate": {"type": "date"},
                    "duration": {"type": "long"},
                    "description": {"type": "text"},
                }
            },
            "dateModified": {"type": "keyword"},
            "recipientIndividual": {
                "properties": {
                    "id": {
                        "type": "keyword"
                    },
                }
            },
            "toIndividualsDetails": {
                "properties": {
                    "primaryGrantReason": {
                        "type": "keyword"
                    },
                    "secondaryGrantReason": {
                        "type": "keyword"
                    },
                    "grantPurpose": {
                        "type": "keyword"
                    },
                }
            },
            "recipientOrganization": {
                "properties": {
                    "addressLocality": {
                        "type": "keyword"
                    },
                    "charityNumber": {
                        "type": "keyword"
                    },
                    "companyNumber": {
                        "type": "keyword"
                    },
                    "id": {
                        "type": "keyword"
                    },
                    "url": {
                        "type": "keyword"
                    },
                    "name": {
                        "type": "text", "analyzer": "english_with_folding"
                    },
                    "streetAddress": {
                        "type": "text", "analyzer": "english_with_folding"
                    },
                    "description": {
                        "type": "text", "analyzer": "english_with_folding"
                    },
                    "addressRegion": {"type": "keyword"},
                    "addressCountry": {"type": "keyword"},
                    "postalCode": {"type": "keyword"},
                    "telephone": {"type": "keyword"},
                    "alternateName": {"type": "keyword"},
                    "email": {"type": "keyword"},
                    "organisationType": {"type": "keyword"},
                    "contactName": {"type": "keyword"},
                    "department": {"type": "keyword"},
                    "location": {
                        "properties": {
                            "id": {
                                "type": "keyword",
                            },
                            "name": {
                                "type": "keyword",
                                "fields": {
                                    "text": {
                                        "type": "text"
                                    }
                                }
                            },
                            "countryCode": {
                                "type": "keyword",
                            },
                            "latitude": {
                                "type": "float"
                            },
                            "longitude": {
                                "type": "float"
                            },
                            "description": {
                                "type": "text",
                            },
                            "geoCode": {
                                "type": "keyword",
                            },
                            "geoCodeType": {
                                "type": "keyword",
                            },
                            "dateModified": {
                                "type": "date",
                                "ignore_malformed": True,
                            }
                        }
                    },
                    "id_and_name": {
                        "type": "keyword"
                    },
                    "dateModified": {
                        "type": "date",
                        "ignore_malformed": True,
                    }
                }
            },
            "beneficiaryLocation": {
                "properties": {
                    "geographic code (from GIFTS)": {"type": "text"},
                    "id": {
                        "type": "keyword",
                        "fields": {
                            "text": {
                                "type": "text"
                            }
                        }
                    },
                    "name": {
                        "type": "keyword",
                        "fields": {
                            "text": {
                                "type": "text"
                            }
                        }
                    },
                    "countryCode": {
                        "type": "keyword",
                    },
                    "latitude": {
                        "type": "float"
                    },
                    "longitude": {
                        "type": "float"
                    },
                    "description": {
                        "type": "keyword",
                        "fields": {
                            "text": {
                                "type": "text"
                            }
                        }
                    },
                    "geoCode": {
                        "type": "keyword",
                    },
                    "geoCodeType": {
                        "type": "keyword",
                    },
                    "dateModified": {
                        "type": "date",
                        "ignore_malformed": True,
                    }
                }
            },
            "fundingOrganization": {
                "properties": {
                    "id": {
                        "type": "keyword"
                    },
                    "name": {
                        "type": "text", "analyzer": "english_with_folding"
                    },
                    "department": {
                        "type": "text", "analyzer": "english_with_folding"
                    },
                    "contactName": {
                        "type": "keyword"
                    },
                    "charityNumber": {
                        "type": "keyword"
                    },
                    "companyNumber": {
                        "type": "keyword"
                    },
                    "streetAddress": {
                        "type": "text", "analyzer": "english_with_folding"
                    },
                    "addressLocality": {
                        "type": "keyword"
                    },
                    "addressRegion": {
                        "type": "keyword"
                    },
                    "addressCountry": {
                        "type": "keyword"
                    },
                    "postalCode": {
                        "type": "keyword",
                    },
                    "telephone": {
                        "type": "keyword",
                    },
                    "alternateName": {
                        "type": "keyword",
                    },
                    "email": {
                        "type": "keyword",
                    },
                    "description": {
                        "type": "text", "analyzer": "english_with_folding"
                    },
                    "organisationType": {
                        "type": "keyword"
                    },
                    "url": {
                        "type": "keyword"
                    },
                    "location": {
                        "properties": {
                            "id": {
                                "type": "keyword",
                            },
                            "name": {
                                "type": "keyword",
                                "fields": {
                                    "text": {
                                        "type": "text"
                                    }
                                }
                            },
                            "countryCode": {
                                "type": "keyword",
                            },
                            "latitude": {
                                "type": "float"
                            },
                            "longitude": {
                                "type": "float"
                            },
                            "description": {
                                "type": "text",
                            },
                            "geoCode": {
                                "type": "keyword",
                            },
                            "geoCodeType": {
                                "type": "keyword",
                            },
                            "dateModified": {
                                "type": "date",
                                "ignore_malformed": True,
                            }
                        }
                    },
                    "id_and_name": {
                        "type": "keyword"
                    }
                }
            },
            "grantProgramme": {
                "properties": {
                    # Include title as keyword and text, so that both facets
                    # and free text search work.
                    # TODO this can now be achieved with multiple types
                    "title_keyword": {
                        "type": "keyword"
                    },
                    "title": {
                        "type": "text", "analyzer": "english_with_folding"
                    },
                    "description": {
                        "type": "text", "analyzer": "english_with_folding"
                    },
                    "url": {
                        "type": "keyword"
                    },
                    "dateModified": {
                        "type": "date",
                        "ignore_malformed": True,
                    },
                }
            },
            "fromOpenCall": {
                "type": "keyword",
            },
            "fundingType": {
                "properties": {
                    "code": {"type": "keyword"},
                    "vocabulary": {"type": "keyword"},
                    "description": {
                        "type": "text", "analyzer": "english_with_folding"
                    },
                    "url": {
                        "type": "keyword"
                    },
                    "dateModified": {
                        "type": "date",
                        "ignore_malformed": True,
                    },
                    "title": {
                        "type": "text", "analyzer": "english_with_folding"
                    },
                }
            },
            "classifications": {
                "properties": {
                    "code": {"type": "keyword"},
                    "vocabulary": {"type": "keyword"},
                    "description": {
                        "type": "text", "analyzer": "english_with_folding"
                    },
                    "url": {
                        "type": "keyword"
                    },
                    "dateModified": {
                        "type": "date",
                        "ignore_malformed": True,
                    },
                    "title": {
                        "type": "text", "analyzer": "english_with_folding"
                    },
                }
            },
            "relatedDocument": {
                "properties": {
                    "id": {
                        "type": "keyword",
                        "fields": {
                            "text": {
                                "type": "text"
                            }
                        }
                    },
                    "title": {
                        "type": "keyword",
                        "fields": {
                            "text": {
                                "type": "text"
                            }
                        }
                    },
                    "url": {
                        "type": "keyword",
                        "fields": {
                            "text": {
                                "type": "text"
                            }
                        }
                    },
                    "description": {
                        "type": "keyword",
                        "fields": {
                            "text": {
                                "type": "text"
                            }
                        }
                    },
                    "documentType": {
                        "type": "keyword",
                        "fields": {
                            "text": {
                                "type": "text"
                            }
                        }
                    },
                    "dateModified": {
                        "type": "date",
                        "ignore_malformed": True,
                    }
                }
            },
            # *Transaction has been left out deliberately
            "relatedActivity": {
                "type": "keyword"
            },
            "dataSource": {
                "type": "keyword",
            },
            "regrantType": {"type": "keyword"},
            "locationScope": {"type": "keyword"},
            "simple_grant_type": {"type": "keyword"},

            "additional_data": {
                "properties": {
                    # Best available grant location
                    "recipientDistrictGeoCode": {
                        "type": "keyword"
                    },
                    "recipientDistrictName": {
                        "type": "keyword"
                    },
                    "recipientRegionName": {
                        "type": "keyword"
                    },
                    "recipientWardName": {
                        "type": "keyword"
                    },
                    # End best available grant location
                    "TSGFundingOrgType": {
                        "type": "keyword"
                    },
                    "TSGRecipientType": {
                        "type": "keyword"
                    },
                    "codeListLookup": {
                        "properties": {
                            "toIndividualsDetails": {
                                "properties": {
                                    "primaryGrantReason": {
                                        "type": "keyword"
                                    },
                                    "secondaryGrantReason": {
                                        "type": "keyword"
                                    },
                                    "grantPurpose": {
                                        "type": "keyword"
                                    },
                                }
                            },
                            "regrantType": {
                                "type": "keyword",
                            }
                        }
                    },
                    "recipientLocation": {
                        "type": "text"
                    },
                    # Is this in use?
                    "recipientOrganizationLocation": {
                        "properties": {
                            "rgn": {
                                "type": "keyword"
                            },
                            "ctry": {
                                "type": "keyword"
                            }
                        }
                    },
                    "GNCanonicalRecipientOrgId": {
                        "type": "keyword"
                    },
                    "GNCanonicalFundingOrgId": {
                        "type": "keyword"
                    },
                    "GNRecipientOrgInfo0": {
                        "properties": {
                            "latestIncome": {
                                "type": "double"
                            },
                            "ageWhenAwarded": {
                                "type": "keyword",
                            }
                        }
                    },
                    "recipientOrgInfos": {
                        "properties": {
                            "organisationTypePrimary": {
                                "type": "keyword"
                            },
                            "latestIncome": {
                                "type": "double"
                            }
                        }
                    },
                    "GNRecipientOrgDistrictName": {
                        "type": "keyword",
                    },
                    "GNBeneficiaryDistrictName": {
                        "type": "keyword",
                    },
                    "GNRecipientOrgRegionName": {
                        "type": "keyword",
                    },
                    "GNBeneficiaryRegionName": {
                        "type": "keyword",
                    },
                    "GNBestCountyName": {
                        "type": "keyword",
                    },
                    "GNBeneficiaryCountyName": {
                        "type": "keyword",
                    },
                    "GNRecipientOrgCountyName": {
                        "type": "keyword",
                    },
                    "GNBestCountryName": {
                        "type": "keyword",
                    },
                    "GNBeneficiaryCountryName": {
                        "type": "keyword",
                    },
                    "GNRecipientOrgCountryName": {
                        "type": "keyword",
                    },
                    "GNGeoCategory": {
                        "type": "keyword",
                    },
                }
            },
            # Additional funding/recipient organisation mappings
            "organizationName": {
                "type": "text",
                "analyzer": "english_with_folding",
                "fields": {
                    "keyword": {
                        "type": "keyword"
                    }
                }
            },
            "orgIDs": {
                "type": "keyword"
            },
            "aggregate": {
                "properties": {
                    "grants": {"type": "double"},
                    "maxAwardDate": {
                        "type": "date",
                        "ignore_malformed": True
                    },
                    "minAwardDate": {
                        "type": "date",
                        "ignore_malformed": True
                    },
                    "currencies": {
                        "properties": {
                            # For Order-by GBP
                            "GBP": {
                                "properties": {
                                    "recipient_org": {
                                        "properties": {
                                            "total": {"type": "double"},
                                        }
                                    }
                                }
                            }
                        }

                    }
                }
            },
        }
    }

    settings = {
        "max_result_window": 500000,
        "analysis": {
            "analyzer": {
                # Based on the english analyzer decribed at
                # https://www.elastic.co/guide/en/elasticsearch/reference/2.4/analysis-lang-analyzer.html#english-analyzer
                "english_with_folding": {
                    "tokenizer": "standard",
                    "filter": [
                        # asciifolding not in the standard english analyzer.
                        "asciifolding",
                        "english_possessive_stemmer",
                        "lowercase",
                        "english_stop",
                        "english_stemmer",
                    ]
                }
            },
            "filter": {
                "english_stop": {
                    "type": "stop",
                    "stopwords": "_english_"
                },
                "english_stemmer": {
                    "type": "stemmer",
                    "language": "english"
                },
                "english_possessive_stemmer": {
                    "type": "stemmer",
                    "language": "possessive_english"
                }
            }
        },
    }

    # Create it
    result = es.indices.create(index=index_name, body={"mappings": mappings, "settings": settings}, ignore=[400])
    if 'error' in result:
        if 'already exists' in result['error']['reason']:
            print('Updating existing index')
        else:
            pprint(result)
            raise Exception("Creating index failed")
    else:
        pprint(result)

    # set cluster level settings

    result = es.cluster.put_settings(body={"persistent": {
        "search.max_buckets": "500000"
    }})


def process_grant(grant, grants_file_path):
    grant['filename'] = os.path.basename(grants_file_path)
    grant['_id'] = str(uuid.uuid4())
    grant['_index'] = ES_INDEX
    grant['dataType'] = 'grant'

    # We use additional_data extensively in GN if it is missing things
    # might not work as expected
    try:
        if not isinstance(grant["additional_data"], dict):
            raise TypeError("additional_data not a dictionary")
    except (TypeError, KeyError):
        warnings.warn("No additional_data block for grant: %s" % grant["id"])
        # initialise the dictionary for our own additional data
        grant["additional_data"] = {}

    # Search helper fields:

    # grant.fundingOrganization.id_and_name
    # grant.recipientOrganization.id_and_name
    # grant.additional_data.GNCanonicalRecipientOrgName
    # grant.additional_data.GNCanonicalFundingOrgName
    update_doc_with_canonical_orgs(grant)
    # grant.title_and_description
    update_doc_with_title_and_description(grant)
    # grant.grantProgramme.title_keyword
    update_doc_with_grantprogramme_title_keyword(grant)
    # grant.actualDates.N.[start,end]DateDateOnly
    # grant.plannedDates.N.[start,end]DateDateOnly
    update_doc_with_dateonly_fields(grant)
    # grant.currency
    update_doc_with_currency_upper_case(grant)
    # grant.simple_grant_type
    update_doc_with_simple_grant_type(grant)
    # grant.additional_data.GNRecipientOrgInfo0
    update_doc_with_first_recipient_org_info(grant)
    # Convenience geo fields:
    #
    # grant.additional_data.GNBeneficiaryRegionName (rgnnm)
    # grant.additional_data.GNRecipientOrgRegionName (rgnnm)
    #
    # grant.additional_data.GNRecipientOrgDistrictName (ladnm)
    # grant.additional_data.GNBeneficiaryDistrictName (ladnm)
    # grant.additional_data.GNBestCountyName (utlanm)
    # grant.additional_data.GNBeneficiaryCountyName (utlanm)
    # grant.additional_data.GNRecipientOrgCountyName (utlanm)
    # grant.additional_data.GNBestCountryName (iso country name)
    # grant.additional_data.GNRecipientCountryName (iso country name)
    # grant.additional_data.GNBeneficiaryCountryName (iso country name)
    update_doc_with_other_locations(grant)
    # update_doc_with_undetermined needs to go last
    update_doc_with_undetermined(grant)
    # Categorize geographic status
    update_doc_with_geo_category(grant)


def process_grant_file_process(process_queue,
                               grants_file_path):
    # Accumulate list of processed grants
    batch = []

    # Open grants file and parse json
    with open(grants_file_path) as fp:
        stream = ijson.items(fp, 'grants.item')
        for grant in stream:
            # Process grant
            # Warning: process_grant eats exceptions and hangs
            try:
                process_grant(grant, grants_file_path)
            except Exception as e:
                print(e)
                continue

            # Add grant to batch
            batch.append(grant)

            if len(batch) > 499:
                # Return batch
                process_queue.put(batch)
                batch = []

        # Send remaining grants
        if len(batch) > 0:
            process_queue.put(batch)

        # Send filename to signal done
        process_queue.put(grants_file_path)


def import_to_elasticsearch(files, clean, recipients=None, funders=None, limit=0, threads=multiprocessing.cpu_count()):

    es = elasticsearch.Elasticsearch(hosts=[ELASTICSEARCH_HOST])
    # Clear any query caches
    print("clearing caches")
    cache.clear()

    # Delete the index
    if clean:
        result = es.indices.delete(index=ES_INDEX, ignore=[404])
        pprint(result)

    maybe_create_index()
    # Allow the server to settle
    time.sleep(1)

    # Disable refreshing index while loading data
    # (marginal performance gains and causing problems for tests)
    #es.indices.put_settings(index=ES_INDEX, body={"refresh_interval": "-1"})

    # Load the organisations data
    def org_generator(filename, data_type):
        with open(filename) as f:
            for obj in ijson.items(f, '', multiple_values=True):
                obj['dataType'] = data_type
                obj['_id'] = str(uuid.uuid4())
                obj['_index'] = ES_INDEX
                obj['currency'] = list(obj["aggregate"]["currencies"].keys())
                obj['organizationName'] = " ".join(new_ordered_names(obj))
                obj['orgIDs'] = new_org_ids(obj)
                # Cache org so no ES lookups needed during indexing
                cache_org_data(obj['id'], data_type, obj)
                yield obj

    if recipients:
        pprint("Loading recipients:")
        result = elasticsearch.helpers.bulk(es, org_generator(recipients, 'recipient'), raise_on_error=False, max_retries=10, initial_backoff=5)
        print(result)
    if funders:
        pprint("Loading funders:")
        result = elasticsearch.helpers.bulk(es, org_generator(funders, 'funder'), raise_on_error=False, max_retries=10, initial_backoff=5)
        print(result)

    # Load the grants data
    def grant_generator(limit, threads):
        grants_loaded = 0
        # Create manager
        with multiprocessing.Manager() as manager:

            # Create a queue that receives processed grants in batches
            process_queue = manager.Queue()

            # Create process pool
            with multiprocessing.Pool(processes=threads) as pool:

                # Create worker processes to process each file
                processes = {}
                for grants_file_path in files:
                    file_type = grants_file_path.split('.')[-1]

                    if file_type != 'json':
                        print('unimportable file {} (bad) file type'.format(grants_file_path))
                        continue

                    # Start worker process for file
                    process = pool.apply_async(process_grant_file_process, args=(process_queue, grants_file_path))

                    # Save in process dictionary
                    processes[grants_file_path] = process

                # Initialise processes done count
                done = 0

                # Loop until done
                while True:
                    # Get a batch of grants from queue
                    batch = process_queue.get()

                    # Check for batch of grants (list)
                    if isinstance(batch, list):
                        # Yield batch for grants individually
                        for item in batch:
                            grants_loaded += 1
                            yield item
                    # Stop signal (not list)
                    else:
                        # Increment done count
                        done += 1

                    # End loop if all processes done
                    if done == len(processes):
                        break

                    if limit and (grants_loaded >= limit):
                        break

    pprint("Loading grants:")
    result = elasticsearch.helpers.bulk(es, grant_generator(limit, threads), raise_on_error=False, max_retries=10, initial_backoff=5)
    pprint(result)

    # Enable refreshing index
    # (marginal performance gains and causing problems for tests)
    #es.indices.put_settings(index=ES_INDEX, body={"refresh_interval": "1s"})

    # Clear any query caches
    cache.clear()


# From 360Insights v2
# bins for organisation age (in days)
AGE_BINS = [x * 365 for x in [-1, 1, 2, 5, 10, 25, 200]]
AGE_BIN_LABELS = [
    "Under 1 year",
    "1-2 years",
    "2-5 years",
    "5-10 years",
    "10-25 years",
    "Over 25 years",
]


def to_band(value, bins, labels):
    bins = bins.copy()
    if value is None:
        return None
    previous_value = bins.pop(0)
    for i, b in enumerate(bins):
        if value > previous_value and value <= b:
            return labels[i]
        previous_value = b


def update_doc_with_other_locations(grant):
    """ This flattens/maps out some embedded location data for easier indexing"""

    # Check the country code list look up for the country name
    try:
        if country := grant["additional_data"]["codeListLookup"].get("recipientOrg_location_countryCode"):
            grant["additional_data"]["GNRecipientOrgCountryName"] = country

        if country := grant["additional_data"]["codeListLookup"].get("beneficiaryLocation_countryCode"):
            grant["additional_data"]["GNBeneficiaryCountryName"] = country
    except KeyError as e:
        # Not all data has a codeListLookup
        warnings.warn(f"Missing {e} for grant['id']")

    # Prior versions of additional_data may not have this field
    # or if locationLookup failed entirely for this grant
    for location in grant["additional_data"].get("locationLookup", []):
        # beneficiaryLocation
        if location["source"] == "beneficiaryLocation":

            if not grant["additional_data"].get("GNBeneficiaryDistrictName"):
                try:
                    grant["additional_data"]["GNBeneficiaryDistrictName"] = location["ladnm"]
                    grant["additional_data"]["GNBeneficiaryDistrictGeoCode"] = location["ladcd"]
                except KeyError:
                    pass

            if not grant["additional_data"].get("GNBeneficiaryCountyName"):
                try:
                    grant["additional_data"]["GNBeneficiaryCountyName"] = location["utlanm"]
                except KeyError:
                    pass

            if not grant["additional_data"].get("GNBeneficiaryRegionName"):
                try:
                    grant["additional_data"]["GNBeneficiaryRegionName"] = location["rgnnm"]
                    grant["additional_data"]["GNBeneficiaryRegionGeoCode"] = location["rgncd"]
                except KeyError:
                    try:
                        # Wales, Scotland, Northern Ireland don't have rgnm so we set them as country
                        grant["additional_data"]["GNBeneficiaryRegionName"] = location["ctrynm"]
                        grant["additional_data"]["GNBeneficiaryRegionGeoCode"] = location["ctrycd"]
                    except KeyError:
                        pass

            # If we couldn't get country code from codelist look up check if it's UK&NI
            if not grant["additional_data"].get("GNBeneficiaryCountryName"):
                try:
                    if location["ctrynm"] in UNITED_KINGDOM_COUNTRIES:
                        grant["additional_data"]["GNBeneficiaryCountryName"] = UNITED_KINGDOM_ISO_NM
                except KeyError:
                    pass

        # recipientOrganizationLocation
        if location["source"] == "recipientOrganizationLocation" or location["source"] == "recipientOrganizationPostcode":

            if not grant["additional_data"].get("GNRecipientOrgCountyName"):
                try:
                    grant["additional_data"]["GNRecipientOrgCountyName"] = location["utlanm"]
                except KeyError:
                    pass

            if not grant["additional_data"].get("GNRecipientOrgDistrictName"):
                try:
                    grant["additional_data"]["GNRecipientOrgDistrictName"] = location["ladnm"]
                    grant["additional_data"]["GNRecipientOrgDistrictGeoCode"] = location["ladcd"]
                except KeyError:
                    pass

            if not grant["additional_data"].get("GNRecipientOrgRegionName"):
                try:
                    grant["additional_data"]["GNRecipientOrgRegionName"] = location["rgnnm"]
                    grant["additional_data"]["GNRecipientOrgRegionGeoCode"] = location["rgncd"]
                except KeyError:
                    try:
                        # Wales, Scotland, Northern Ireland don't have rgnm so we set them as country
                        grant["additional_data"]["GNRecipientOrgRegionName"] = location["ctrynm"]
                        grant["additional_data"]["GNRecipientOrgRegionGeoCode"] = location["ctrycd"]
                    except KeyError:
                        pass

            # If we couldn't get country code from codelist above look up check if it's UK&NI
            if not grant["additional_data"].get("GNRecipientOrgCountryName"):
                if location["ctrynm"] in UNITED_KINGDOM_COUNTRIES:
                    grant["additional_data"]["GNRecipientOrgCountryName"] = UNITED_KINGDOM_ISO_NM

        # Best County name - Prefer beneficiary then recipient org
        if not grant["additional_data"].get("GNBestCountyName"):
            try:
                grant["additional_data"]["GNBestCountyName"] = grant["additional_data"]["GNBeneficiaryCountyName"]
            except KeyError:
                try:
                    grant["additional_data"]["GNBestCountyName"] = grant["additional_data"]["GNRecipientOrgCountyName"]
                except KeyError:
                    pass

    # End looping over locations

    # Best Country name - Prefer beneficiary then recipient org
    if not grant["additional_data"].get("GNBestCountryName"):
        if country := grant["additional_data"].get("GNBeneficiaryCountryName"):
            grant["additional_data"]["GNBestCountryName"] = country
        elif country := grant["additional_data"].get("GNRecipientOrgCountryName"):
            grant["additional_data"]["GNBestCountryName"] = country


def update_doc_with_undetermined(grant):
    """ Checks certain additional data fields and assigns them to the value of "Undetermined"
        if no value so that they can be aggregated/filtered on. Note the recipient* fields come in
        via the datastore due to legacy reasons.
    """

    for key in ["GNBeneficiaryDistrictName",
                "GNRecipientOrgDistrictName",
                "GNRecipientOrgRegionName",
                "GNBeneficiaryRegionName",
                "GNBestCountyName",
                "GNRecipientOrgCountyName",
                "GNBeneficiaryCountyName",
                "GNBeneficiaryCountryName",
                "GNBestCountryName",
                "GNRecipientOrgCountryName",
                "recipientDistrictGeoCode",
                "recipientDistrictName",
                "recipientRegionName",
                "recipientWardName"
                ]:
        if not grant["additional_data"].get(key):
            grant["additional_data"][key] = "Undetermined"


def update_doc_with_geo_category(grant):
    """Categorize grants by geographic determination status.
        - "UK": Grants with location in the United Kingdom
        - "International": Grants with location outside the UK (including when best country is undetermined but beneficiary/recipient has international data)
        - "Undetermined": Grants with truly no geographic location data
    """
    best_country = grant["additional_data"].get("GNBestCountryName")
    beneficiary_country = grant["additional_data"].get("GNBeneficiaryCountryName")
    recipient_org_country = grant["additional_data"].get("GNRecipientOrgCountryName")
    
    # Check if any location data indicates international (outside UK)
    is_international = False
    
    # Check beneficiary country
    if beneficiary_country and beneficiary_country not in ["Undetermined", UNITED_KINGDOM_ISO_NM]:
        is_international = True
    
    # Check recipient org country
    if recipient_org_country and recipient_org_country not in ["Undetermined", UNITED_KINGDOM_ISO_NM]:
        is_international = True
    
    # Check best country
    if best_country and best_country not in ["Undetermined", UNITED_KINGDOM_ISO_NM]:
        is_international = True
    
    # Categorize based on findings
    if is_international:
        grant["additional_data"]["GNGeoCategory"] = "International"
    elif best_country == "Undetermined" and beneficiary_country == "Undetermined" and recipient_org_country == "Undetermined":
        grant["additional_data"]["GNGeoCategory"] = "Undetermined"
    else:
        # Has some UK data or is clearly UK
        grant["additional_data"]["GNGeoCategory"] = "UK"


def update_doc_with_first_recipient_org_info(grant):
    grant["additional_data"]["GNRecipientOrgInfo0"] = {}

    try:
        grant["additional_data"]["GNRecipientOrgInfo0"]["latestIncome"] = grant["additional_data"]["recipientOrgInfos"][0]["latestIncome"]
    except (KeyError, IndexError):
        pass

    try:
        days_old = (date_parser.parse(grant["awardDate"], ignoretz=True) - date_parser.parse(grant["additional_data"]["recipientOrgInfos"][0]["dateRegistered"], ignoretz=True)).days
        # We encode the label values in the index e.g. "Under 1 year" because these are for view purposes only
        # and pre-computing them into buckets is more efficient rather than when at the retrieving the results time.
        grant["additional_data"]["GNRecipientOrgInfo0"]["ageWhenAwarded"] = to_band(days_old, AGE_BINS, AGE_BIN_LABELS)
    except (KeyError, IndexError, date_parser.ParserError):
        pass


def update_doc_with_canonical_orgs(grant):
    """ Uses our org data from the datastore to add canonical org data to additional_data"""
    # RecipientOrganisation
    if grant_recipient_org := grant.get("recipientOrganization", [""])[0]:
        try:
            recipient_org = get_org(grant_recipient_org["id"], "recipient")
            grant["additional_data"]["GNCanonicalRecipientOrgName"] = recipient_org[0]
            grant["additional_data"]["GNCanonicalRecipientOrgId"] = recipient_org[1]
        except KeyError:
            grant["additional_data"]["GNCanonicalRecipientOrgName"] = grant["recipientOrganization"][0]["name"]
            grant["additional_data"]["GNCanonicalRecipientOrgId"] = grant["recipientOrganization"][0]["id"]

        # Legacy search helper field used for *_datatables
        grant["recipientOrganization"][0]["id_and_name"] = json.dumps(
            [grant["additional_data"]["GNCanonicalRecipientOrgName"],
            grant["additional_data"]["GNCanonicalRecipientOrgId"]]
        )

    # FundingOrganisation
    try:
        funding_org = get_org(grant["fundingOrganization"][0]["id"], "funder")
        grant["additional_data"]["GNCanonicalFundingOrgName"] = funding_org[0]
        grant["additional_data"]["GNCanonicalFundingOrgId"] = funding_org[1]
    except KeyError:
        grant["additional_data"]["GNCanonicalFundingOrgName"] = grant["fundingOrganization"][0]["name"]
        grant["additional_data"]["GNCanonicalFundingOrgId"] = grant["fundingOrganization"][0]["id"]

    # Legacy search helper field used for *_datatables
    grant["fundingOrganization"][0]["id_and_name"] = json.dumps(
        [grant["additional_data"]["GNCanonicalFundingOrgName"],
        grant["additional_data"]["GNCanonicalFundingOrgId"]])


def update_doc_with_simple_grant_type(grant):
    grant["simple_grant_type"] = "For regrant" if grant.get("regrantType") else "Direct grant"


def update_doc_with_currency_upper_case(grant):
    currency = grant.get('currency')
    if currency:
        grant['currency'] = currency.upper()


def update_doc_with_title_and_description(grant):
    """
    Update ElasticSearch with the new key 'title_and_description'.
    """
    description = grant.get('description') if grant.get('description') else ''
    title = grant.get('title') if grant.get('title') else ''
    grant['title_and_description'] = title + ' ' + description


def update_doc_with_grantprogramme_title_keyword(grant):
    if 'grantProgramme' in grant and isinstance(grant['grantProgramme'], list):
        for grant_programme in grant['grantProgramme']:
            if 'title' in grant_programme:
                grant_programme['title_keyword'] = grant_programme['title']


def update_doc_with_dateonly_fields(grant):
    """
    If possible parse the date to only show the date part
    rather than the full ISO date
    """
    def add_dateonly(parent, key):
        try:
            datetime = date_parser.parse(parent.get(key))
            parent[key + 'DateOnly'] = datetime.date().isoformat()
        except (ValueError, TypeError):
            parent[key + 'DateOnly'] = parent.get(key)

    add_dateonly(grant, 'awardDate')

    for dates in grant.get('plannedDates', []) + grant.get('actualDates', []):
        add_dateonly(dates, 'startDate')
        add_dateonly(dates, 'endDate')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Import 360 files in a directory to elasticsearch')
    parser.add_argument('--clean', help='Delete existing data before import', action='store_true')
    parser.add_argument('--recipients', help='recipients file')
    parser.add_argument('--funders', help='funders file')
    parser.add_argument('files', help='files to import', nargs='*')
    parser.add_argument('--limit', type=int, default=0, nargs="?", help="Limit the total number of grants to import to the nearest batch size")
    parser.add_argument('--threads', type=int, default=None, nargs="?", help="Override default of threadss = cpu count")
    args = parser.parse_args()

    import_to_elasticsearch(args.files, args.clean, args.recipients, args.funders, args.limit, args.threads)
