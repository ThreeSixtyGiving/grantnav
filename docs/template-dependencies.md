# GrantNav template structure

## Overview
GrantNav templates are stored in the `grantnav/frontend/templates` directory:

* `components/` stores (mostly) reusable components.
* `pages/` stores the layouts for the main pages of GrantNav.
* `tokens/` contains SVG snippets for rendering icons.
* `widgets/` contains the widget-builder widgets.
* The base template and 404 page are in the root of `grantnav/frontend/templates`.

## Dependency graph
The following (partial) dependency graph for a subset of the templates can be [rendered using Mermaid.js](https://mermaid.live/edit#pako:eNqVV11z2ygU_SsMzya10jiJ9eCHpt196uzObGc6s1FHxQJLbCXQAIqTzSS_vQOSLYRAbfxic8_RvUf3A_AzLAShMIUIoYwXgh9YmWYcgBo_iU6ngNY_Mm7BQy2ORYWlBl8-ZNxwAPjKSEm1Oi1Vty8lbivwB6s1lXeiaQWnXKv73sB4CYqzMQXfx8W7g2Wod9-_9b7Mp7flqmsaLJ9m9qPEbUtlb6eczGT8STmVuHZ0DJaoCjc6kaIl4sjzPtwI1AITxstcPFBZY0dXi8slOf9QLIvqozhy48FRNf4EWClRMKwpAUemK0AGNjhI0QBlPdg4nvAeQSf69EUGY06wxr-S58jqDU6uwEFIoCvq6gjJmEQvJeY674FcUtXVegT7tco10zUdzQN7KHy-F49RjFBVSNZqJvhCIxgN6gve19RtBmsF2pijHWHlK2RJ8_dSuQXC1rxXpmKofqqpiov-9NgKqcNtYgpBLW5mytQ13sc9zxY_33daC54X6mER_08tZbPviw9Ynltkj6XfJrTZU2LGJNine-yN-qk_MGFiZt3XoviRY_KAeUFJBD6e9qIQ-quX-dtM1P1nzLg_Y_Y7IHUW59BxQuU8vqQFa5l5-Rk0kRwS95euqOy12Z8LqirROG1ImNKSFc6kCVm6Y1eG5mW2X4LX11c3Q856JL3lWf9geHtc03ZLT40ps8vZFJ1zHGothHZudUP9daZMq-dSEdqN1XAbe3w21NFLzOP0oA2PNEK7ad2jtHMzRBmnDonSzBbxOwEH3lLEgTINOTm0AEK789wN-PR0Rmg335DnHLe6MXQ6yVGWP9dRole76aXG0xQBp5JiJF9RjBcWNNymwoJ8MChoRooImvE8QYEbg6PK4QzF9iR70NeAc--AXnDgUBYd2bN80c-J4bnxLpOeixjqp8zePL1np7ZpxTzMLVRPmFzMZtmf38_CO2eIMBWyRJyrit_9luOHiGMK4QqWkhGYHnCt6Ao2VDbYrOGz8ZZBXdGGZjAFGZSUdI-oELWQGcz4C1zBFvN_hWhgqmVHV1CKrqzOvrqWYE0_MlxK3JytkpoU3ImOa5gmV8kKUsK0kJ_7P2P2P5l1DNNn-AhTlLy_2K6T6_X1ZrO92by_Sm5X8AmmNxfby-16e5tcbi9vLq-uk5cV_N9qSS4225vb6-16s1lfJebr5SfVm-ON).
```mermaid
---
config:
  layout: elk
---
flowchart TB

    Widgets

    subgraph FilterComponents[Filtering components: `components/filters/`]
        filter_summary
        filter_wrapper
    end

    subgraph GeneralComponents[General components: `components/`]
        dropdown_filter
        loading_overlay
        pager
    end

    subgraph SearchDownloadComponents[Components associated with download from search pages: `components/search-download/`]
        download_data
    end

    subgraph SearchComponents[Search components for the search page: `components/search/`]
        grant_search_result
        results_title
        search_summary_box
        search_summary_description
    end

    subgraph GrantsTableComponents[Grants table components: `components/grants-table/`]
        grants_table
        grants_table_scripts
        grants_table_styles
    end

    subgraph ExportComponents[Components for exporting data: `components/`]
        export_data_button_csv
        export_data_button_json
    end

    subgraph SearchBars[Search bar components for embedding: `components/search-bars/`]
        search_radio
        search_block_advanced
        search_block_widgets
        search_block
    end

    subgraph SearchPages[Main search pages: `pages/`]
        search
        search_funders
        search_recipients
        search_widgets
    end

    subgraph OtherPages[Other pages: `pages/`]
        home
        district
        org
        region
    end

    GeneralComponents ~~~ SearchPages ~~~ SearchComponents
    GeneralComponents ~~~ SearchPages ~~~ FilterComponents
    GeneralComponents ~~~ SearchPages ~~~ SearchBars
    GeneralComponents ~~~ OtherPages ~~~  ExportComponents

    search_block_advanced-->search
    search_block_widgets-->search_widgets
    search_block-->home
    search_radio-->search_block_advanced
    search_radio-->search_block_widgets

    export_data_button_csv-->district
    export_data_button_csv-->org
    export_data_button_csv-->region

    export_data_button_json-->district
    export_data_button_json-->org
    export_data_button_json-->region

    download_data --> search

    dropdown_filter-->grants_table
    dropdown_filter-->search
    dropdown_filter-->search_funders
    dropdown_filter-->search_recipients
    dropdown_filter-->search_widgets

    filter_summary-->search
    filter_summary-->search_funders
    filter_summary-->search_recipients
    filter_summary-->search_widgets

    filter_wrapper-->search
    filter_wrapper-->search_funders
    filter_wrapper-->search_recipients
    filter_wrapper-->search_widgets

    grant_search_result-->search

    grants_table-->search
    grants_table-->Widgets

    grants_table_scripts-->search
    grants_table_scripts-->Widgets

    grants_table_styles-->search
    grants_table_styles-->Widgets

    loading_overlay-->search
    loading_overlay-->search_widgets

    pager-->search
    pager-->search_funders
    pager-->search_recipients

    results_title-->search

    search_summary_box-->search
    search_summary_box-->search_funders
    search_summary_box-->search_recipients

    search_summary_description-->search
    search_summary_description-->search_widgets

```

## District, Org and Region pages
These list specific dependencies for the main pages.

### Other main pages
#### `pages/district.html`
 - `extends` `base.html`
 - `include` `components/currency-stats/currency_stats.html`
 - `include` `components/currency-stats/currency_stats_modal.html`
 - `include` `components/export-data-button--csv.html`
 - `include` `components/export-data-button--json.html`

#### `pages/org/org.html`
 - `extends` `base.html`
 - `include` `pages/org/_partials/org-page-funder.html`
 - `include` `pages/org/_partials/org-page-publisher.html`
 - `include` `pages/org/_partials/org-page-recipient.html`
 - `include` `components/currency-stats/currency_stats_modal.html`

#### `pages/region.html`
 - `extends` `base.html`
 - `include` `components/currency-stats/currency_stats.html` **reusable**
 - `include` `components/currency-stats/currency_stats_modal.html` **reusable**
 - `include` `components/export-data-button--csv.html`
 - `include` `components/export-data-button--json.html`

### Search pages
#### Funders: `pages/search_funders/search_funders.html`
 - `extends` `base.html`
 - `include` `pages/search_funders/_partials/funder-search-block.html`
 - `include` `pages/search_funders/_partials/funder-search-result.html`
 - `include` `components/dropdown-filter.html`
 - `include` `components/filters/filter-summary.html`
 - `include` `components/filters/filter-wrapper.html`
 - `include` `components/pager.html`
 - `include` `components/search/search-summary-box.html`

#### Funders: `pages/search_recipients/search_recipients.html`
 - `extends` `base.html`
 - `include` `pages/search_recipients/_partials/recipient-search-block.html`
 - `include` `pages/search_recipients/_partials/recipient-search-result.html`
 - `include` `components/dropdown-filter.html`
 - `include` `components/filters/filter-summary.html`
 - `include` `components/filters/filter-wrapper.html`
 - `include` `components/pager.html`
 - `include` `components/search/search-summary-box.html`

#### Widgets: `pages/search_widgets.html`
 - `extends` `base.html`
 - `include` `components/dropdown-filter.html`
 - `include` `components/filters/filter-summary.html`
 - `include` `components/filters/filter-wrapper.html`
 - `include` `components/loading-overlay.html`
 - `include` `components/search/search-summary-description.html`
 - `include` `components/search-bars/widgets.html`

#### Main search page `pages/search.html`
 - `extends` `base.html`
 - `include` `components/dropdown-filter.html`
 - `include` `components/filters/filter-summary.html`
 - `include` `components/filters/filter-wrapper.html`
 - `include` `components/grants-table/grants_table.html`
 - `include` `components/grants-table/grants_table_scripts.html`
 - `include` `components/grants-table/grants_table_styles.html`
 - `include` `components/loading-overlay.html`
 - `include` `components/pager.html`
 - `include` `components/search/grant-search-result.html`
 - `include` `components/search/results-title.html`
 - `include` `components/search/search-summary-box.html`
 - `include` `components/search/search-summary-description.html`
 - `include` `components/search-bars/advanced.html`
 - `include` `components/search-download/download-data.html`
