"""
Code Generation Functions for Health Data Science Pipeline
==========================================================

This module contains functions to generate PySpark code for various
pipeline steps based on user configuration.
"""

def generate_parameters_code(cohort_start, cohort_end, follow_up_end, production_date):
    """Generate parameters notebook code"""
    return f"""# Study Parameters
# ================
# Define temporal parameters for your study

cohort_entry_start_date = '{cohort_start}'
cohort_entry_end_date = '{cohort_end}'
follow_up_end_date = '{follow_up_end}'
production_date = '{production_date}'
"""

def generate_project_config_code(db, dsa, dss, hds_central):
    """Generate project_config.ipynb code"""
    dbc = f"{db}_collab"

    return f"""# Project Configuration
# =====================

import sys
import os
import shutil

# Project directory
project_directory = os.path.basename(os.path.dirname(dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()))

# Parent directory
parent_directory = (f'/Workspace{{os.path.dirname(os.path.dirname(dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()))}}')

# Username
username = spark.sql('select current_user() as user').collect()[0]['user']

# Set working directory to parent to read in functions
os.chdir(f'{{parent_directory}}')
project_name = f'{{project_directory}}'
project_folder = f'{{parent_directory}}/{{project_name}}/'

# Assign to environment
os.environ['USERNAME'] = username
os.environ['PROJECT_FOLDER'] = project_folder
os.environ['PROJECT_NAME'] = project_name

# Disable cache
spark.conf.set("spark.databricks.io.cache.enabled", "false")

# Database names
db = '{db}'
dbc = f'{{db}}_collab'
dsa = '{dsa}'
dss = '{dss}'

# Copy current table_mapping from table_management
hds_central = f'{hds_central}'
hds_central_management = f'{{hds_central}}/hds_table_management'
hds_central_monitoring = f'{{hds_central}}/hds_table_monitoring'
table_mapping_source = f'{{hds_central_management}}/config/table_mapping.json'
table_mapping_destination = f'{{parent_directory}}/{{project_directory}}/config/table_mapping.json'
shutil.copyfile(table_mapping_source, table_mapping_destination);
table_mapping_path = f'{{parent_directory}}/{{project_directory}}/config/table_mapping.json'

archived_base_path = f'{{hds_central_monitoring}}/outputs'
archive_folders = [f for f in os.listdir(archived_base_path) if os.path.isdir(os.path.join(archived_base_path, f))]
"""

def generate_table_directory_code(archive_date, project_name, include_tables):
    """Generate D03-create_table_directory.py code"""

    archive_date_underscore = archive_date.replace("-", "_")

    # Parse which output tables to include
    table_mapping = {
        "cohort_demographics (D04)": ("cohort_demographics", "D04-person_id_and_demographics"),
        "prior_events (D05)": ("prior_mi_events", "D05-prior_mi"),
        "index_events (D06)": ("index_mi_events", "D06-index_mi"),
        "lsoa_imd_region (D07)": ("cohort_lsoa_imd_region", "D07-lsoa_region_imd"),
        "measurements (D09a)": ("cohort_measures", "D09a-measurements"),
        "comorbidities (D09b)": ("cohort_comorbs", "D09b-comorbidities"),
        "medications (D09c)": ("cohort_medications", "D09c-medications"),
        "condition_identification (D09d)": ("cohort_covid_infection", "D09d-covid_infection"),
        "outcomes (D10)": ("cohort_outcomes", "D10-outcomes"),
        "cohort_final (D11)": ("cohort_final", "D11-combine_tables")
    }

    # Build output table section
    output_tables_section = ""
    for table_label in include_tables:
        if table_label in table_mapping:
            table_name, comment = table_mapping[table_label]
            output_tables_section += f"""
    # {comment}
    '{table_name}': {{
        'database': dsa,
        'table_name': f'{{project_name}}__{table_name}'
    }},
"""

    project_name_code = "project_name = os.environ['PROJECT_NAME']" if not project_name else f"project_name = '{project_name}'"

    code = f"""# Create Table Directory
# ======================

%run ./project_config

%run ./parameters

import json
import os
from functions.json_utils import write_json_file

# Database names
db = 'dars_nic_391419_j3w9t'
dbc = f'{{db}}_collab'
dsa = 'dsa_391419_j3w9t_collab'
dss = 'dss_corporate'

# Project name
{project_name_code}

# Table directory
archive_date = '{archive_date}'
archive_date_underscore = archive_date.replace("-", "_")

table_directory = {{
    # Provisioned datasets
    'gdppr': {{
        'database': dbc,
        'table_name': 'gdppr_dars_nic_391419_j3w9t_archive',
        'archive_date': archive_date
    }},
    'gdppr_all_versions': {{
        'database': dbc,
        'table_name': 'gdppr_dars_nic_391419_j3w9t_archive',
    }},
    'hes_apc': {{
        'database': dbc,
        'table_name': 'hes_apc_all_years_archive',
        'archive_date': archive_date
    }},
    'hes_op': {{
        'database': dbc,
        'table_name': 'hes_op_all_years_archive',
        'archive_date': archive_date
    }},
    'hes_ae': {{
        'database': dbc,
        'table_name': 'hes_ae_all_years_archive',
        'archive_date': archive_date
    }},
    'deaths': {{
        'database': dbc,
        'table_name': 'deaths_dars_nic_391419_j3w9t_archive',
        'archive_date': archive_date
    }},
    'primary_care_meds': {{
        'database': dbc,
        'table_name': 'primary_care_meds_dars_nic_391419_j3w9t_archive',
        'archive_date': archive_date
    }},
    'token_pseudo_id_lookup': {{
        'database': dbc,
        'table_name': 'token_pseudo_id_lookup_archive',
        'archive_date': archive_date
    }},

    # HDS Common Tables - Demographics
    'gdppr_demographics': {{
        'database': dsa,
        'table_name': f'hds_curated_assets__gdppr_demographics',
        'max_archive_date': archive_date
    }},
    'demographics': {{
        'database': dsa,
        'table_name': f'hds_curated_assets__demographics_{{archive_date_underscore}}',
    }},
    'lsoa_multisource': {{
        'database': dsa,
        'table_name': f'hds_curated_assets__lsoa_multisource_{{archive_date_underscore}}',
    }},

    # HDS Common Tables - HES-APC
    'hes_apc_diagnosis': {{
        'database': dsa,
        'table_name': f'hds_curated_assets__hes_apc_diagnosis_{{archive_date_underscore}}',
    }},
    'hes_apc_procedure': {{
        'database': dsa,
        'table_name': f'hds_curated_assets__hes_apc_procedure_{{archive_date_underscore}}',
    }},

    # HDS Common Tables - Other
    'covid_positive': {{
        'database': dsa,
        'table_name': f'hds_curated_assets__covid_positive_{{archive_date_underscore}}',
    }},
    {output_tables_section}
}}

# Write table_directory
write_json_file(table_directory, path='./config/table_directory.json')
"""

    return code

def generate_condition_identification_code(condition_name, curated_table_name,
                                            source_priority_text, lookback_days,
                                            lookforward_days, target_date_column,
                                            input_cohort_name, output_table_name):
    """Generate D09d-condition_identification.ipynb code"""

    if curated_table_name:
        # Parse source priority
        source_priority_dict = ""
        if source_priority_text:
            lines = source_priority_text.strip().split('\n')
            for line in lines:
                if ':' in line:
                    source, priority = line.split(':')
                    source = source.strip()
                    priority = priority.strip()
                    source_priority_dict += f"    '{source}': {priority},\n"

        code = f"""# {condition_name.replace('_', ' ').title()} Identification
# {'=' * 60}

%run ./project_config

%run ./parameters

from pyspark.sql import functions as f, DataFrame
from pyspark.sql.window import Window
from functions import load_table, save_table, map_column_values
from functools import reduce

# Load tables
{input_cohort_name} = load_table('{input_cohort_name}')
display({input_cohort_name}.limit(100))

{condition_name} = load_table('{curated_table_name}')
display({condition_name}.limit(100))

# Prepare datasets with source priority
{condition_name}_source_priority = {{
{source_priority_dict}}}

{condition_name}_prepared = (
    {condition_name}
    .filter(f.col('data_source').isin(list({condition_name}_source_priority.keys())))
    .transform(
        map_column_values,
        map_dict={condition_name}_source_priority,
        column='data_source', new_column='source_priority'
    )
)

# Cohort dates
cohort_prepared = (
    {input_cohort_name}
    .select(
        'person_id',
        f.date_sub('{target_date_column}', {lookback_days}).alias('min_date'),
        f.date_add('{target_date_column}', {lookforward_days}).alias('max_date')
    )
)

# Match to cohort
{condition_name}_all_events = (
    {condition_name}_prepared
    .join(
        cohort_prepared,
        on='person_id', how='inner'
    )
    .filter("(date >= min_date) AND (date <= max_date)")
)

save_table({condition_name}_all_events, '{condition_name}_all_events')

# Aggregate to get last event
{condition_name}_all_events = load_table('{condition_name}_all_events')

_win = Window.partitionBy('person_id').orderBy(f.col('date').desc(), 'source_priority')

{condition_name}_last_event = (
    {condition_name}_all_events
    .withColumn('rank', f.row_number().over(_win))
    .filter('rank = 1')
    .withColumn('flag', f.lit(1))
)

{condition_name}_last_event = (
    {condition_name}_last_event
    .select(
        'person_id',
        f.col('flag').alias('{condition_name}_flag'),
        f.col('date').alias('{condition_name}_date'),
        f.col('data_source').alias('{condition_name}_source')
    )
)

save_table({condition_name}_last_event, '{condition_name}_last_event')

# Save table
{input_cohort_name} = load_table('{input_cohort_name}')
{condition_name}_last_event = load_table('{condition_name}_last_event')

{output_table_name} = (
    {input_cohort_name}
    .select('person_id')
    .join(
        {condition_name}_last_event,
        on='person_id', how='left'
    )
)

save_table({output_table_name}, '{output_table_name}')

# Display
{output_table_name} = load_table('{output_table_name}')
display({output_table_name}.limit(100))
"""
    else:
        code = f"""# {condition_name.replace('_', ' ').title()} Identification using Codelists
# {'=' * 60}

%run ./project_config

%run ./parameters

from pyspark.sql import functions as f, DataFrame
from pyspark.sql.window import Window
from functions import load_table, save_table, read_csv_file
from functools import reduce

# TODO: Add codelist configuration and matching logic
# This template requires you to specify codelists for the condition
"""

    return code

def generate_demographics_code(include_valid_nhs, demographic_fields, output_table_name):
    """Generate demographics and cohort setup code"""
    fields_str = ", ".join([f"'{field}'" for field in demographic_fields])

    code = """# Demographics & Cohort Setup
# ============================

%run ./project_config

%run ./parameters

from pyspark.sql import functions as f
from functions.table_management import load_table, save_table
from functions.functions import tabstat, count_var

# Load tables
token_pseudo_id_lookup = load_table('token_pseudo_id_lookup')
demographics = load_table('demographics')

display(token_pseudo_id_lookup.limit(50))
display(demographics.limit(50))

# Select relevant person_id flags
"""

    if include_valid_nhs:
        code += """cohort_person_id = (
    token_pseudo_id_lookup
    .select(f.col('pseudo_id').alias('person_id'), 'valid_nhs_number')
)
"""
    else:
        code += """cohort_person_id = (
    token_pseudo_id_lookup
    .select(f.col('pseudo_id').alias('person_id'))
)
"""

    code += f"""
# Add study dates
cohort_study_dates = (
    cohort_person_id
    .withColumn('cohort_entry_start_date', f.to_date(f.lit(cohort_entry_start_date)))
    .withColumn('cohort_entry_end_date', f.to_date(f.lit(cohort_entry_end_date)))
    .withColumn('follow_up_end_date', f.to_date(f.lit(follow_up_end_date)))
    .withColumn('production_date', f.to_date(f.lit(production_date)))
)

# Append demographic information
{output_table_name} = (
    cohort_study_dates
    .join(
        demographics
        .select('person_id', {fields_str}),
        on='person_id', how='left'
    )
)

# Save table
save_table({output_table_name}, '{output_table_name}')

# Display
{output_table_name} = load_table('{output_table_name}')
display({output_table_name}.limit(50))
"""
    return code

def generate_data_checks_code(datasets, include_viz, figsize):
    """Generate data quality checks code"""
    datasets_str = ", ".join([f'"{ds}"' for ds in datasets])

    code = f"""# Data Quality Checks
# ====================

%run ./project_config

from functions.table_monitoring import data_quality_report, get_latest_archive
from functions import read_json_file

# Define datasets to check
table_name_list = [{datasets_str}]

# Get latest archive
latest_archive = get_latest_archive(archive_folders)
print(f"Using archive: {{latest_archive}}")

# Run data quality report
"""

    if include_viz:
        code += f"""data_quality_report(
    table_name_list=table_name_list,
    outputs_folder=f'{{archived_base_path}}/{{latest_archive}}',
    figsize=({figsize}, {figsize}),
    include_text=True
)
"""
    else:
        code += """data_quality_report(
    table_name_list=table_name_list,
    outputs_folder=f'{archived_base_path}/{latest_archive}',
    include_text=True
)
"""

    return code

def generate_prior_condition_code(condition_name, snomed_codelist_path, icd10_codelist_path,
                                   use_gdppr, use_hes_apc, lookback_years,
                                   input_cohort_name, output_cohort_name):
    """Generate prior condition identification code"""
    code = f"""# Prior {condition_name.replace('_', ' ').title()} Identification
# {'=' * 60}

%run ./project_config

%run ./parameters

from pyspark.sql import functions as f, DataFrame
from pyspark.sql.window import Window
from functions import load_table, save_table, read_csv_file
from functools import reduce

# Load tables
{input_cohort_name} = load_table('{input_cohort_name}')
"""

    if use_hes_apc:
        code += """hes_apc_diagnosis = load_table('hes_apc_diagnosis')
"""

    if use_gdppr:
        code += """gdppr = load_table('gdppr', method='gdppr')
"""

    code += f"""
display({input_cohort_name}.limit(50))

# Prepare codelists
"""

    if use_gdppr:
        code += f"""dict_codelists_snomed = {{
    "{condition_name}": "{snomed_codelist_path}",
}}

list_codelists_snomed = [
    read_csv_file(codelist_path)
    .withColumn('phenotype', f.lit(phenotype))
    for phenotype, codelist_path in dict_codelists_snomed.items()
]

codelist_snomed = reduce(DataFrame.unionByName, list_codelists_snomed)
display(codelist_snomed)
"""

    if use_hes_apc:
        code += f"""
dict_codelists_icd10 = {{
    "{condition_name}": "{icd10_codelist_path}",
}}

list_codelists_icd10 = [
    read_csv_file(codelist_path)
    .withColumn('phenotype', f.lit(phenotype))
    for phenotype, codelist_path in dict_codelists_icd10.items()
]

codelist_icd10 = reduce(DataFrame.unionByName, list_codelists_icd10)
display(codelist_icd10)
"""

    code += f"""
# Prepare datasets
"""

    if use_gdppr:
        code += """gdppr_prepared = (
    gdppr
    .select(
        'person_id', 'date', 'code',
        f.lit('gdppr').alias('data_source'),
        f.lit(1).alias('source_priority')
    )
)
"""

    if use_hes_apc:
        code += """
hes_apc_prepared = (
    hes_apc_diagnosis
    .select(
        'person_id', 'code',
        f.col('epistart').alias('date'),
        f.lit('hes_apc').alias('data_source'),
        f.lit(2).alias('source_priority')
    )
)
"""

    if lookback_years:
        code += f"""
# Prepare cohort dates (looking back {lookback_years} years)
cohort_prepared = (
    {input_cohort_name}
    .select(
        'person_id',
        f.date_sub('cohort_entry_start_date', {lookback_years}*365).alias('min_date'),
        f.date_sub('cohort_entry_start_date', 1).alias('max_date')
    )
)
"""
    else:
        code += f"""
# Prepare cohort dates (from birth to cohort start)
cohort_prepared = (
    {input_cohort_name}
    .select(
        'person_id',
        f.col('date_of_birth').alias('min_date'),
        f.date_sub('cohort_entry_start_date', 1).alias('max_date')
    )
)
"""

    code += """
# Perform matching
"""

    if use_gdppr:
        code += """gdppr_matched = (
    gdppr_prepared
    .join(
        f.broadcast(codelist_snomed),
        on='code', how='inner'
    )
    .join(
        cohort_prepared,
        on='person_id', how='inner'
    )
    .filter("(date >= min_date) AND (date <= max_date)")
)
"""

    if use_hes_apc:
        code += """
hes_apc_matched = (
    hes_apc_prepared
    .join(
        f.broadcast(codelist_icd10),
        on='code', how='inner'
    )
    .join(
        cohort_prepared,
        on='person_id', how='inner'
    )
    .filter("(date >= min_date) AND (date <= max_date)")
)
"""

    code += f"""
# Combine matched events
"""

    if use_gdppr and use_hes_apc:
        code += f"""{condition_name}_events = (
    gdppr_matched
    .unionByName(hes_apc_matched)
)
"""
    elif use_gdppr:
        code += f"""{condition_name}_events = gdppr_matched
"""
    else:
        code += f"""{condition_name}_events = hes_apc_matched
"""

    code += f"""
save_table({condition_name}_events, '{condition_name}_events')

# Aggregate to get earliest event per person
{condition_name}_events = load_table('{condition_name}_events')

_win = Window.partitionBy('person_id').orderBy('date', 'source_priority')

{condition_name}_earliest = (
    {condition_name}_events
    .withColumn('rank', f.row_number().over(_win))
    .filter('rank = 1')
    .withColumn('flag', f.lit(1))
)

{condition_name}_earliest = (
    {condition_name}_earliest
    .groupBy('person_id')
    .pivot('phenotype')
    .agg(
        f.first('flag').alias('flag'),
        f.first('date').alias('date'),
        f.first('code').alias('code'),
        f.first('data_source').alias('source')
    )
)

save_table({condition_name}_earliest, '{condition_name}_earliest')

# Append to cohort
{input_cohort_name} = load_table('{input_cohort_name}')
{condition_name}_earliest = load_table('{condition_name}_earliest')

{output_cohort_name} = (
    {input_cohort_name}
    .join(
        {condition_name}_earliest,
        on='person_id', how='left'
    )
)

save_table({output_cohort_name}, '{output_cohort_name}')

# Display
{output_cohort_name} = load_table('{output_cohort_name}')
display({output_cohort_name}.limit(250))
"""

    return code

def generate_index_event_code(event_name, snomed_codelist_path, icd10_codelist_path,
                               event_selection, hes_diagnosis_position,
                               input_cohort_name, output_cohort_name):
    """Generate index event identification code"""

    # Parse HES diagnosis position
    if hes_diagnosis_position == "Primary diagnosis only (position = 1)":
        diag_filter = '.filter("diag_position = 1")'
    elif hes_diagnosis_position == "Positions 1-2":
        diag_filter = '.filter("diag_position IN (1, 2)")'
    else:
        diag_filter = ''

    # Parse event selection
    if "First" in event_selection:
        order_by = 'date'
    else:
        order_by = 'f.col("date").desc()'

    code = f"""# {event_name.replace('_', ' ').title()} Event Identification
# {'=' * 60}

%run ./project_config

%run ./parameters

from pyspark.sql import functions as f, DataFrame
from pyspark.sql.window import Window
from functions import load_table, save_table, read_csv_file
from functools import reduce

# Load tables
{input_cohort_name} = load_table('{input_cohort_name}')
hes_apc_diagnosis = load_table('hes_apc_diagnosis')
gdppr = load_table('gdppr', method='gdppr')

display({input_cohort_name}.limit(50))
display(hes_apc_diagnosis.limit(50))
display(gdppr.limit(50))

# Prepare codelists
dict_codelists_snomed = {{
    "{event_name}": "{snomed_codelist_path}",
}}

list_codelists_snomed = [
    read_csv_file(codelist_path)
    .withColumn('phenotype', f.lit(phenotype))
    for phenotype, codelist_path in dict_codelists_snomed.items()
]

codelist_snomed = reduce(DataFrame.unionByName, list_codelists_snomed)
display(codelist_snomed)

dict_codelists_icd10 = {{
    "{event_name}": "{icd10_codelist_path}",
}}

list_codelists_icd10 = [
    read_csv_file(codelist_path)
    .withColumn('phenotype', f.lit(phenotype))
    for phenotype, codelist_path in dict_codelists_icd10.items()
]

codelist_icd10 = reduce(DataFrame.unionByName, list_codelists_icd10)
display(codelist_icd10)

# Prepare datasets
gdppr_prepared = (
    gdppr
    .select(
        'person_id', 'date', 'code',
        f.lit('gdppr').alias('data_source'),
        f.lit(1).alias('source_priority')
    )
)

hes_apc_prepared = (
    hes_apc_diagnosis
    {diag_filter}
    .select(
        'person_id', 'code',
        f.col('epistart').alias('date'),
        f.lit('hes_apc').alias('data_source'),
        f.lit(2).alias('source_priority')
    )
)

# Prepare cohort dates
cohort_prepared = (
    {input_cohort_name}
    .select(
        'person_id',
        f.col('cohort_entry_start_date').alias('min_date'),
        f.col('cohort_entry_end_date').alias('max_date')
    )
)

# Perform matching
gdppr_matched = (
    gdppr_prepared
    .join(
        f.broadcast(codelist_snomed),
        on='code', how='inner'
    )
    .join(
        cohort_prepared,
        on='person_id', how='inner'
    )
    .filter("(date >= min_date) AND (date <= max_date)")
)

hes_apc_matched = (
    hes_apc_prepared
    .join(
        f.broadcast(codelist_icd10),
        on='code', how='inner'
    )
    .join(
        cohort_prepared,
        on='person_id', how='inner'
    )
    .filter("(date >= min_date) AND (date <= max_date)")
)

# Combine
{event_name}_events = (
    gdppr_matched
    .unionByName(hes_apc_matched)
)

save_table({event_name}_events, '{event_name}_events')

# Aggregate to get {'first' if 'First' in event_selection else 'last'} event per person
{event_name}_events = load_table('{event_name}_events')

_win = Window.partitionBy('person_id').orderBy({order_by}, 'source_priority')

{event_name}_earliest = (
    {event_name}_events
    .withColumn('rank', f.row_number().over(_win))
    .filter('rank = 1')
    .withColumn('flag', f.lit(1))
)

{event_name}_earliest = (
    {event_name}_earliest
    .groupBy('person_id')
    .pivot('phenotype')
    .agg(
        f.first('flag').alias('flag'),
        f.first('date').alias('date'),
        f.first('code').alias('code'),
        f.first('data_source').alias('source')
    )
)

save_table({event_name}_earliest, '{event_name}_earliest')

# Append to cohort
{input_cohort_name} = load_table('{input_cohort_name}')
{event_name}_earliest = load_table('{event_name}_earliest')

{output_cohort_name} = (
    {input_cohort_name}
    .join(
        {event_name}_earliest,
        on='person_id', how='left'
    )
)

save_table({output_cohort_name}, '{output_cohort_name}')

# Display
{output_cohort_name} = load_table('{output_cohort_name}')
display({output_cohort_name}.limit(500))
"""

    return code

def generate_measurements_code(measurements_config, lookback_years, lookforward_days,
                                target_date_column, input_cohort_name, output_table_name):
    """Generate measurements extraction code"""

    # Build codelists dictionary
    codelists_dict = "\n    ".join([
        f'"{m["name"]}": "{m["codelist_path"]}",'
        for m in measurements_config
    ])

    # Build min/max value dictionaries
    min_values_dict = "\n    ".join([
        f'"{m["name"]}": {m["min_value"]},'
        for m in measurements_config
    ])

    max_values_dict = "\n    ".join([
        f'"{m["name"]}": {m["max_value"]},'
        for m in measurements_config
    ])

    code = f"""# Measurements Extraction
# =======================

%run ./project_config

%run ./parameters

from pyspark.sql import functions as f, DataFrame
from pyspark.sql.window import Window
from functions import load_table, save_table, read_csv_file, map_column_values
from functions.functions import union_dataframe_list

# Load tables
{input_cohort_name} = load_table('{input_cohort_name}')
display({input_cohort_name}.limit(100))

gdppr = load_table('gdppr', method='gdppr')
display(gdppr.limit(100))

# Codelists
dict_codelists_snomed = {{
    {codelists_dict}
}}

dict_min_values = {{
    {min_values_dict}
}}

dict_max_values = {{
    {max_values_dict}
}}

list_codelists_snomed = [
    read_csv_file(codelist_path)
    .withColumn('phenotype', f.lit(phenotype))
    for phenotype, codelist_path in dict_codelists_snomed.items()
]

codelist_snomed = spark.createDataFrame(union_dataframe_list(list_codelists_snomed))

codelist_snomed = (
    codelist_snomed
    .transform(
        map_column_values,
        map_dict=dict_min_values, column='phenotype', new_column='min_value'
    )
    .transform(
        map_column_values,
        map_dict=dict_max_values, column='phenotype', new_column='max_value'
    )
)

display(codelist_snomed)

# Prepare datasets
gdppr_prepared = (
    gdppr
    .select(
        'person_id', 'date', 'code',
        f.col('value1_condition').alias('value')
    )
)

# Cohort dates
cohort_prepared = (
    {input_cohort_name}
    .select(
        'person_id',
        f.date_sub('{target_date_column}', {lookback_years}*365).alias('min_date'),
        f.date_add('{target_date_column}', {lookforward_days}).alias('max_date'),
        f.col('{target_date_column}').alias('target_date')
    )
)

# Perform matching
measures_code_matched = (
    gdppr_prepared
    .join(
        f.broadcast(codelist_snomed),
        on='code', how='inner'
    )
    .filter(f.col('value').between(f.col('min_value'), f.col('max_value')))
)

measures_cohort_matched = (
    measures_code_matched
    .join(
        cohort_prepared,
        on='person_id', how='inner'
    )
    .filter(f.col('date').between(f.col('min_date'), f.col('max_date')))
)

# Aggregate and pivot wide (get value closest to target date)
_window = Window.partitionBy('person_id', 'phenotype').orderBy(f.col('abs_date_diff'))

measures_aggregated = (
    measures_cohort_matched
    .withColumn('abs_date_diff', f.abs(f.datediff('date', 'target_date')))
    .withColumn('rank', f.rank().over(_window))
    .filter(f.col('rank') == 1)
)

measures_wide = (
    measures_aggregated
    .groupBy('person_id')
    .pivot('phenotype')
    .agg(
        f.first('value').alias('value'),
        f.first('date').alias('date')
    )
)

# Save table
{output_table_name} = (
    {input_cohort_name}
    .select('person_id')
    .join(measures_wide, on='person_id', how='left')
)

save_table({output_table_name}, '{output_table_name}')

# Display
{output_table_name} = load_table('{output_table_name}')
display({output_table_name}.limit(100))
"""

    return code

def generate_comorbidities_code(comorbidities_config, date_range_option,
                                 target_date_column, input_cohort_name, output_table_name):
    """Generate comorbidities identification code"""

    # Build codelists dictionaries
    snomed_dict = "\n    ".join([
        f'"{c["name"]}": "{c["snomed_path"]}",'
        for c in comorbidities_config
    ])

    icd10_dict = "\n    ".join([
        f'"{c["name"]}": "{c["icd10_path"]}",'
        for c in comorbidities_config
    ])

    # Determine date range
    if "day before" in date_range_option:
        max_date_expr = f"f.date_sub('{target_date_column}', 1).alias('max_date')"
    else:
        max_date_expr = f"f.col('{target_date_column}').alias('max_date')"

    code = f"""# Comorbidities Identification
# =============================

%run ./project_config

%run ./parameters

from pyspark.sql import functions as f, DataFrame
from pyspark.sql.window import Window
from functions import load_table, save_table, read_csv_file
from functions.functions import union_dataframe_list

# Load tables
{input_cohort_name} = load_table('{input_cohort_name}')
display({input_cohort_name}.limit(100))

gdppr = load_table('gdppr', method='gdppr')
display(gdppr.limit(100))

hes_apc_diagnosis = load_table('hes_apc_diagnosis')
display(hes_apc_diagnosis.limit(100))

# Codelists
dict_codelists_snomed = {{
    {snomed_dict}
}}

list_codelists_snomed = [
    read_csv_file(codelist_path)
    .withColumn('phenotype', f.lit(phenotype))
    for phenotype, codelist_path in dict_codelists_snomed.items()
]

codelist_snomed = spark.createDataFrame(union_dataframe_list(list_codelists_snomed))
display(codelist_snomed)

dict_codelists_icd10 = {{
    {icd10_dict}
}}

list_codelists_icd10 = [
    read_csv_file(codelist_path)
    .withColumn('phenotype', f.lit(phenotype))
    for phenotype, codelist_path in dict_codelists_icd10.items()
]

codelist_icd10 = spark.createDataFrame(union_dataframe_list(list_codelists_icd10))
display(codelist_icd10)

# Prepare datasets
gdppr_prepared = (
    gdppr
    .select(
        'person_id', 'date', 'code',
        f.lit('gdppr').alias('data_source'),
        f.lit(1).alias('source_priority')
    )
)

hes_apc_prepared = (
    hes_apc_diagnosis
    .select(
        'person_id', 'code',
        f.col('epistart').alias('date'),
        f.lit('hes_apc').alias('data_source'),
        f.lit(2).alias('source_priority')
    )
)

# Cohort dates
cohort_prepared = (
    {input_cohort_name}
    .select(
        'person_id',
        f.col('date_of_birth').alias('min_date'),
        {max_date_expr}
    )
)

# Perform matching
gdppr_matched = (
    gdppr_prepared
    .join(
        f.broadcast(codelist_snomed),
        on='code', how='inner'
    )
    .join(
        cohort_prepared,
        on='person_id', how='inner'
    )
    .filter("(date >= min_date) AND (date <= max_date)")
)

hes_apc_matched = (
    hes_apc_prepared
    .join(
        f.broadcast(codelist_icd10),
        on='code', how='inner'
    )
    .join(
        cohort_prepared,
        on='person_id', how='inner'
    )
    .filter("(date >= min_date) AND (date <= max_date)")
)

# Combine matches
comorbs_all_events = (
    gdppr_matched
    .unionByName(hes_apc_matched)
)

save_table(comorbs_all_events, 'comorbs_all_events')

# Aggregate and pivot wide (get last event)
comorbs_all_events = load_table('comorbs_all_events')

_win = Window.partitionBy('person_id', 'phenotype').orderBy(f.col('date').desc(), 'source_priority')

comorbs_last_event = (
    comorbs_all_events
    .withColumn('rank', f.row_number().over(_win))
    .filter('rank = 1')
    .withColumn('flag', f.lit(1))
)

comorbs_last_event = (
    comorbs_last_event
    .groupBy('person_id')
    .pivot('phenotype')
    .agg(
        f.first('flag').alias('flag'),
        f.first('date').alias('date'),
        f.first('code').alias('code'),
        f.first('data_source').alias('source')
    )
)

save_table(comorbs_last_event, 'comorbs_last_event')

# Save table
{input_cohort_name} = load_table('{input_cohort_name}')
comorbs_last_event = load_table('comorbs_last_event')

{output_table_name} = (
    {input_cohort_name}
    .select('person_id')
    .join(
        comorbs_last_event,
        on='person_id', how='left'
    )
)

save_table({output_table_name}, '{output_table_name}')

# Display
{output_table_name} = load_table('{output_table_name}')
display({output_table_name}.limit(100))
"""

    return code

def generate_medications_code(medications_config, date_range_option, lookback_years,
                               lookforward_days, event_to_capture, target_date_column,
                               input_cohort_name, output_table_name):
    """Generate medications extraction code"""

    # Build BNF codelists dictionary
    bnf_dict = "\n    ".join([
        f'"{m["name"]}": "{m["bnf_path"]}",'
        for m in medications_config
    ])

    # Determine date range
    if "2 years before birth" in date_range_option:
        min_date_expr = "f.date_sub('date_of_birth', 2*365).alias('min_date')"
    elif "Custom" in date_range_option and lookback_years:
        min_date_expr = f"f.date_sub('{target_date_column}', {lookback_years}*365).alias('min_date')"
    else:
        min_date_expr = "f.col('date_of_birth').alias('min_date')"

    if lookforward_days and lookforward_days > 0:
        max_date_expr = f"f.date_add('{target_date_column}', {lookforward_days}).alias('max_date')"
    else:
        max_date_expr = f"f.col('{target_date_column}').alias('max_date')"

    # Determine aggregation
    if "Last" in event_to_capture:
        order_by = "f.col('date').desc()"
    else:
        order_by = "'date'"

    code = f"""# Medications Extraction
# ======================

%run ./project_config

%run ./parameters

from pyspark.sql import functions as f, DataFrame
from pyspark.sql.window import Window
from functions import load_table, save_table, read_csv_file
from functions.functions import union_dataframe_list

# Load tables
{input_cohort_name} = load_table('{input_cohort_name}')
display({input_cohort_name}.limit(100))

primary_care_meds = load_table('primary_care_meds', method='primary_care_meds')
display(primary_care_meds.limit(100))

# Codelists
dict_codelists_bnf = {{
    {bnf_dict}
}}

list_codelists_bnf = [
    read_csv_file(codelist_path)
    .withColumn('phenotype', f.lit(phenotype))
    for phenotype, codelist_path in dict_codelists_bnf.items()
]

codelist_bnf = spark.createDataFrame(union_dataframe_list(list_codelists_bnf))
display(codelist_bnf)

# Prepare datasets
primary_care_meds_prepared = (
    primary_care_meds
    .select(
        'person_id',
        f.col('prescribedbnfcode').alias('code'),
        f.col('processingperioddate').alias('date'),
        f.lit('primary_care_meds').alias('data_source'),
        f.lit(1).alias('source_priority')
    )
)

# Cohort dates
cohort_prepared_meds = (
    {input_cohort_name}
    .select(
        'person_id',
        {min_date_expr},
        {max_date_expr}
    )
)

# Perform matching
primary_care_meds_matched = (
    primary_care_meds_prepared
    .join(
        f.broadcast(codelist_bnf),
        on='code', how='inner'
    )
    .join(
        cohort_prepared_meds,
        on='person_id', how='inner'
    )
    .filter("(date >= min_date) AND (date <= max_date)")
)

medications_all_events = primary_care_meds_matched

save_table(medications_all_events, 'medications_all_events')

# Aggregate and pivot wide
medications_all_events = load_table('medications_all_events')

_win = Window.partitionBy('person_id', 'phenotype').orderBy({order_by}, 'source_priority')

medications_last_event = (
    medications_all_events
    .withColumn('rank', f.row_number().over(_win))
    .filter('rank = 1')
    .withColumn('flag', f.lit(1))
)

medications_last_event = (
    medications_last_event
    .groupBy('person_id')
    .pivot('phenotype')
    .agg(
        f.first('flag').alias('flag'),
        f.first('date').alias('date'),
        f.first('code').alias('code'),
        f.first('data_source').alias('source')
    )
)

save_table(medications_last_event, 'medications_last_event')

# Save table
{input_cohort_name} = load_table('{input_cohort_name}')
medications_last_event = load_table('medications_last_event')

{output_table_name} = (
    {input_cohort_name}
    .select('person_id')
    .join(
        medications_last_event,
        on='person_id', how='left'
    )
)

save_table({output_table_name}, '{output_table_name}')

# Display
{output_table_name} = load_table('{output_table_name}')
display({output_table_name}.limit(100))
"""

    return code

def generate_outcomes_code(outcomes_config, follow_up_start, start_offset_days,
                            follow_up_end, event_to_capture, target_date_column,
                            input_cohort_name, output_table_name):
    """Generate outcomes identification code"""

    # Determine follow-up end expression
    if "death" in follow_up_end.lower():
        max_date_expr = "f.least(f.col('date_of_death'), f.col('follow_up_end_date')).alias('max_date')"
    else:
        max_date_expr = "f.col('follow_up_end_date').alias('max_date')"

    # Build codelists configuration
    codelists_dict = {}
    for outcome in outcomes_config:
        coding_system = outcome['coding_system'].lower().replace('-', '')
        if coding_system not in codelists_dict:
            codelists_dict[coding_system] = []
        codelists_dict[coding_system].append(outcome)

    # Determine aggregation
    if "First" in event_to_capture:
        order_by = "f.col('date').asc()"
    else:
        order_by = "f.col('date').desc()"

    code = f"""# Outcomes Identification
# =======================

%run ./project_config

%run ./parameters

from pyspark.sql import functions as f, DataFrame
from pyspark.sql.window import Window
from functions import load_table, save_table, read_csv_file
from functions.functions import union_dataframe_list

# Load tables
{input_cohort_name} = load_table('{input_cohort_name}')
display({input_cohort_name}.limit(100))

"""

    # Load appropriate data sources
    if any(o['data_source'] == 'HES APC Procedure' for o in outcomes_config):
        code += """hes_apc_procedure = load_table('hes_apc_procedure')
display(hes_apc_procedure.limit(100))
"""

    # Generate codelists
    for coding_system, outcomes in codelists_dict.items():
        dict_str = "\n    ".join([
            f'"{o["name"]}": "{o["codelist_path"]}",'
            for o in outcomes
        ])

        code += f"""
# {coding_system.upper()} Codelists
dict_codelists_{coding_system} = {{
    {dict_str}
}}

list_codelists_{coding_system} = [
    read_csv_file(codelist_path)
    .withColumn('phenotype', f.lit(phenotype))
    for phenotype, codelist_path in dict_codelists_{coding_system}.items()
]

codelist_{coding_system} = spark.createDataFrame(union_dataframe_list(list_codelists_{coding_system}))
display(codelist_{coding_system})
"""

    # Prepare datasets based on data source
    code += f"""
# Prepare datasets
"""

    if any(o['data_source'] == 'HES APC Procedure' for o in outcomes_config):
        code += """hes_apc_procedure_prepared = (
    hes_apc_procedure
    .select(
        'person_id', 'code',
        f.col('procedure_date').alias('date'),
        f.lit('hes_apc_procedure').alias('data_source'),
        f.lit(1).alias('source_priority')
    )
)
"""

    code += f"""
# Cohort dates
cohort_prepared = (
    {input_cohort_name}
    .select(
        'person_id',
        f.date_add('{target_date_column}', {start_offset_days}).alias('min_date'),
        {max_date_expr}
    )
)

# Perform matching
"""

    if any(o['data_source'] == 'HES APC Procedure' for o in outcomes_config):
        code += """hes_apc_procedure_matched = (
    hes_apc_procedure_prepared
    .join(
        f.broadcast(codelist_opcs),
        on='code', how='inner'
    )
    .join(
        cohort_prepared,
        on='person_id', how='inner'
    )
    .filter("(date >= min_date) AND (date <= max_date)")
)

outcomes_all_events = hes_apc_procedure_matched
"""

    code += f"""
save_table(outcomes_all_events, 'outcomes_all_events')

# Aggregate
outcomes_all_events = load_table('outcomes_all_events')

_win = Window.partitionBy('person_id', 'phenotype').orderBy({order_by}, 'source_priority')

outcomes_{'first' if 'First' in event_to_capture else 'last'}_event = (
    outcomes_all_events
    .withColumn('rank', f.row_number().over(_win))
    .filter('rank = 1')
    .withColumn('flag', f.lit(1))
)

outcomes_{'first' if 'First' in event_to_capture else 'last'}_event = (
    outcomes_{'first' if 'First' in event_to_capture else 'last'}_event
    .groupBy('person_id')
    .pivot('phenotype')
    .agg(
        f.first('flag').alias('flag'),
        f.first('date').alias('date'),
        f.first('code').alias('code'),
        f.first('data_source').alias('source')
    )
)

save_table(outcomes_{'first' if 'First' in event_to_capture else 'last'}_event, 'outcomes_{'first' if 'First' in event_to_capture else 'last'}_event')

# Save table
{input_cohort_name} = load_table('{input_cohort_name}')
outcomes_{'first' if 'First' in event_to_capture else 'last'}_event = load_table('outcomes_{'first' if 'First' in event_to_capture else 'last'}_event')

{output_table_name} = (
    {input_cohort_name}
    .select('person_id')
    .join(
        outcomes_{'first' if 'First' in event_to_capture else 'last'}_event,
        on='person_id', how='left'
    )
)

save_table({output_table_name}, '{output_table_name}')

# Display
{output_table_name} = load_table('{output_table_name}')
display({output_table_name}.limit(100))
"""

    return code

def generate_geographic_code(target_date_column, lookback_years, lookforward_days,
                              source_priority, imd_mapping_path, region_mapping_path,
                              input_cohort_name, output_table_name):
    """Generate geographic data extraction code"""

    # Sort source priority
    sorted_sources = sorted(source_priority, key=lambda x: x[1])
    priority_dict_str = "\n    ".join([
        f"'{source}': {priority},"
        for source, priority in sorted_sources
    ])

    code = f"""# Geographic Data (LSOA, Region, IMD)
# ====================================

%run ./project_config

%run ./parameters

from pyspark.sql import functions as f, DataFrame
from pyspark.sql.window import Window
from functions import load_table, save_table, read_csv_file, map_column_values
from functools import reduce

# Load tables
{input_cohort_name} = load_table('{input_cohort_name}')
lsoa_multisource = load_table('lsoa_multisource')

display({input_cohort_name}.limit(50))
display(lsoa_multisource.limit(50))

# Load mapping files
mapping_lsoa_imd = (
    read_csv_file('{imd_mapping_path}')
    .select(
        f.col('lsoa11cd').alias('lsoa'),
        f.col('IMDDecil').alias('imd_decile')
    )
)

display(mapping_lsoa_imd)

mapping_lsoa_region = (
    read_csv_file('{region_mapping_path}')
    .select(
        f.col('LSOA11CD').alias('lsoa'),
        f.col('RGN11NM').alias('region')
    )
)

display(mapping_lsoa_region)

# Prepare LSOA multisource with priority
lsoa_source_priority = {{
    {priority_dict_str}
}}

lsoa_prepared = (
    lsoa_multisource
    .filter(f.col('data_source').isin(list(lsoa_source_priority.keys())))
    .transform(
        map_column_values,
        map_dict=lsoa_source_priority,
        column='data_source', new_column='source_priority'
    )
)

display(lsoa_prepared.limit(100))

# Prepare cohort dates
cohort_prepared = (
    {input_cohort_name}
    .select(
        'person_id',
        f.col('{target_date_column}').alias('target_date'),
        f.date_sub('{target_date_column}', {lookback_years}*365).alias('min_date'),
        f.date_add('{target_date_column}', {lookforward_days}).alias('max_date')
    )
    .filter("target_date IS NOT NULL")
)

display(cohort_prepared.limit(100))

# Join, filter and aggregate
lsoa_joined = (
    cohort_prepared
    .join(
        lsoa_prepared,
        on='person_id', how='inner'
    )
)

lsoa_filtered = (
    lsoa_joined
    .filter(f.col('record_date').between(f.col('min_date'), f.col('max_date')))
)

_window = Window.partitionBy('person_id').orderBy('abs_date_diff', 'source_priority')

lsoa_closest = (
    lsoa_filtered
    .withColumn('date_diff', f.datediff('record_date', 'target_date'))
    .withColumn('abs_date_diff', f.abs(f.col('date_diff')))
    .withColumn('rank', f.rank().over(_window))
    .filter(f.col('rank') == 1)
)

lsoa_selected = (
    lsoa_closest
    .select(
        'person_id', 'lsoa',
        f.col('data_source').alias('lsoa_source'),
        f.col('record_date').alias('lsoa_date')
    )
)

# Join IMD and Region
lsoa_mapped = (
    lsoa_selected
    .join(
        f.broadcast(mapping_lsoa_imd),
        on='lsoa', how='left'
    )
    .join(
        f.broadcast(mapping_lsoa_region),
        on='lsoa', how='left'
    )
)

# Append to cohort
{output_table_name} = (
    {input_cohort_name}
    .join(
        lsoa_mapped,
        on='person_id', how='left'
    )
)

save_table({output_table_name}, '{output_table_name}')

# Display
{output_table_name} = load_table('{output_table_name}')
display({output_table_name}.limit(1000))
"""

    return code

def generate_combine_tables_code(table_names, output_table_name, include_row_count):
    """Generate combine tables code"""

    # Build table list string
    table_list_str = "\n    ".join([f"{name}," for name in table_names])

    # Build load statements
    load_statements = "\n".join([f"{name} = load_table('{name}')" for name in table_names])

    code = f"""# Combine Tables
# ===============

%run ./project_config

%run ./parameters

from pyspark.sql import functions as f, DataFrame
from functions import load_table, save_table
from functools import reduce

# Load tables
{load_statements}

# Create list of tables to combine
list_cohort_tables = [
    {table_list_str}
]

# Combine all tables using left joins
{output_table_name} = reduce(lambda df1, df2: df1.join(df2, on=['person_id'], how='left'), list_cohort_tables)

"""

    if include_row_count:
        code += f"""# Validate row counts
expected_rows = {table_names[0]}.count()
final_rows = {output_table_name}.count()

print(f"Expected rows (from {table_names[0]}): {{expected_rows}}")
print(f"Final cohort rows: {{final_rows}}")

if expected_rows != final_rows:
    print("WARNING: Row count mismatch! Check your joins.")
else:
    print("Row count validation: PASSED")

"""

    code += f"""# Save final cohort
save_table({output_table_name}, '{output_table_name}')

# Display
{output_table_name} = load_table('{output_table_name}')
display({output_table_name}.limit(1000))
"""

    return code
