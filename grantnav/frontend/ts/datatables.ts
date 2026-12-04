import { truncate } from './utils/string-handling.ts';
import { DataTable, AjaxData, Options} from 'datatables.net-bs';
import 'datatables.net-responsive-bs';
import 'datatables.net-scroller-bs';


/**
 * Data to be passed to the server when reading recipients data.
 * 
 * @interface AjaxDataRecipientsDataTable
 * @member {string} funder_id - Id of the funder.
 * @member {string} currency - Currency string.
 */
interface AjaxDataRecipientsDataTable extends AjaxData {
    funder_id: string,
    currency: string,
}

/**
 * Data to be passed to the server when reading grants data.
 * 
 * @interface AjaxDataRecipientsDataTable
 * @member {string} recipientDistrictName - Name of the recipient district.
 */
interface AjaxDataGrantsDataTable extends AjaxData {
    recipientDistrictName: string,
}

/**
 * Initialise an HTML table element using DataTables.
 * 
 * Combines per-table options with a set of common options and initialises the table.
 * 
 * @param {string | HTMLElement} element - the element or id selector for the table
 * @param {Options} additionalOptions - options to add to the defaults when initialising the DataTable.
 */
function initialiseServerSideDataTable(element: string | HTMLElement, additionalOptions: Options): void {
    const commonOptions: Options = {
        serverSide: true,
        responsive: {
            breakpoints: [
                { name: 'mobile-l', width: 575 }
            ]
        },
        searching: true,
        autoWidth: true,
        scrollY: '400px',
        dom: 'fit',
    };

    new DataTable(element, {...commonOptions, ...additionalOptions});
};

function initialiseGenericDataTable(element: string | HTMLElement): void {
    new DataTable(element, {
        responsive: {
            breakpoints: [
                { name: 'mobile-l', width: 575 }
            ]
        },
        dom: 'fit',
        scrollY: 'auto',
        scroller: {
            displayBuffer: 15,
        }
    });
}

/**
 * Render a recipient organisation name string from table row data
 * @param {unknown} data - Data for the cell.
 * @param {string} type - Type of data requested by DataTables.
 * @param {unknown} row - Full row data unprocessed by DataTables.
 * @returns {string}
 */
function renderRecipientOrganisationName(data: unknown, type: string, row: unknown): string {
    if (row.recipientOrganization) {
        return `<a href="/org/${row.recipientOrganization[0].id}">${truncate(data || row.recipientOrganization[0].id, 30)}</a>`;
    } else {
        return 'Individual';
    }
}

/**
 * Render a funding organisation name string from table row data
 * @param {unknown} data - Data for the cell.
 * @param {string} type - Type of data requested by DataTables.
 * @param {unknown} row - Full row data unprocessed by DataTables.
 * @returns {string}
 */
function renderFundingOrganisationName(data: unknown, type: string, row: unknown) {
    return `<a href="/org/${row.fundingOrganization[0].id}">${truncate(data, 30)}</a>`;
}

/**
 * Render an organisation name string from table row data
 * @param {unknown} data - Data for the cell.
 * @param {string} type - Type of data requested by DataTables.
 * @param {unknown} row - Full row data unprocessed by DataTables.
 * @returns {string}
 */
function renderOrgName(data: unknown, type: string, row: unknown): string {
    return `<a href="/org/${encodeURIComponent(row.org_id)}">${truncate(data, 20)}</a>`;
}

/**
 * Render a grant title string from table row data
 * @param {unknown} data - Data for the cell.
 * @param {string} type - Type of data requested by DataTables.
 * @param {unknown} row - Full row data unprocessed by DataTables.
 * @returns {string}
 */
function renderGrantTitle(data: unknown, type: string, row: unknown): string {
    return `<a href="/grant/${encodeURIComponent(row.id)}">Grant title - ${data} - ${truncate(data, 40)}</a>`;
}

/**
 * Auto initialise all the data tables.
 */

// All the generic tables first.
const orgRecipientTable0 = document.getElementById('org-recipient-datatable-0');
if (orgRecipientTable0) initialiseGenericDataTable(orgRecipientTable0);
const orgRecipientTable1 = document.getElementById('org-recipient-datatable-1');
if (orgRecipientTable1) initialiseGenericDataTable(orgRecipientTable1);
const orgFunderTable0 = document.getElementById('org-funder-datatable-0');
if (orgFunderTable0) initialiseGenericDataTable(orgFunderTable0);

// Recipients.
const recipients_datatable = document.getElementById('recipients_datatable');
const orgIds = document.getElementById('orgIDs');
if (recipients_datatable && orgIds) {
    initialiseServerSideDataTable(recipients_datatable, {
        scroller: {
            displayBuffer: 15,
        },
        order: [[2, 'desc']],
        language: {
            info: '_START_ to _END_ of _TOTAL_',
            search: 'Search Recipients'
        },
        ajax: {
            url: recipients_datatable!.dataset.tableUrl,
            data: function (d: AjaxDataRecipientsDataTable) {
                d.funder_id = orgIds!.textContent;
                d.currency = recipients_datatable!.dataset.funderCurrency!;
            }
        },
        columnDefs: [
            {
                orderSequence: ['asc', 'desc'],
                targets: '_all'
            }
        ],
        columns: [
            { data: 'org_name', width: '10px', render: renderOrgName },
            { data: 'count' },
            { data: 'sum' },
            { data: 'max' },
            { data: 'min' }
        ]
    });
};

// Grants.
const grants_datatable = document.getElementById('grants_datatable');
if (grants_datatable) {
    initialiseServerSideDataTable(grants_datatable, {
        serverSide: true,
        scroller: {
            displayBuffer: 20,
        },
        order: [[0, 'desc']],
        language: {
            info: '_START_ to _END_ of _TOTAL_',
            search: 'Search All Fields'
        },
        ajax: {
            url: grants_datatable.dataset.tableUrl,
            data: function (d: AjaxDataGrantsDataTable) {
                d.recipientDistrictName = grants_datatable!.dataset.districtName!;
            }
        },
        columns: [
            { data: 'title', orderable: false, render: renderGrantTitle },
            { data: 'amountAwarded', className: 'amount' },
            { data: 'fundingOrganization.0.name', render: renderFundingOrganisationName },
            { data: 'recipientOrganization.0.name', render: renderRecipientOrganisationName },
            { data: 'awardDate' },
            { data: 'description' }
        ]
    })
}
