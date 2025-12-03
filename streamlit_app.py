"""
Streamlit Code Generator for Health Data Science Pipeline
==========================================================

This application helps users generate code for various aspects of their
health data science project pipelines based on the standard pipeline template.
"""

import streamlit as st
from datetime import date
import json

# Page configuration
st.set_page_config(
    page_title="HDS Pipeline Code Generator",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import code generation modules
from code_generators import (
    generate_parameters_code,
    generate_demographics_code,
    generate_prior_condition_code,
    generate_index_event_code,
    generate_measurements_code,
    generate_comorbidities_code,
    generate_medications_code,
    generate_outcomes_code,
    generate_geographic_code,
    generate_combine_tables_code,
    generate_data_checks_code
)

def main():
    """Main application function"""

    # Title and description
    st.title("🏥 Health Data Science Pipeline Code Generator")
    st.markdown("""
    Generate customized code for your health data science pipeline based on the
    **BHFDSC Standard Pipeline** template. This tool helps you create notebooks for
    cohort construction, feature extraction, and outcome identification.
    """)

    # Sidebar navigation
    st.sidebar.title("📋 Navigation")

    page = st.sidebar.radio(
        "Select Code Generator:",
        [
            "📊 Study Parameters",
            "👥 Demographics & Cohort Setup",
            "🔍 Data Quality Checks",
            "📅 Prior Conditions/Events",
            "⚡ Index Events",
            "📏 Measurements Extraction",
            "🩺 Comorbidities",
            "💊 Medications",
            "🎯 Outcomes",
            "📍 Geographic Data (LSOA/IMD)",
            "🔗 Combine Tables"
        ]
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📚 About")
    st.sidebar.info("""
    This tool generates PySpark code for health data pipelines using NHS datasets
    (GDPPR, HES, etc.) following best practices from the BHF Data Science Centre.
    """)

    # Main content area
    if page == "📊 Study Parameters":
        show_parameters_generator()
    elif page == "👥 Demographics & Cohort Setup":
        show_demographics_generator()
    elif page == "🔍 Data Quality Checks":
        show_data_checks_generator()
    elif page == "📅 Prior Conditions/Events":
        show_prior_condition_generator()
    elif page == "⚡ Index Events":
        show_index_event_generator()
    elif page == "📏 Measurements Extraction":
        show_measurements_generator()
    elif page == "🩺 Comorbidities":
        show_comorbidities_generator()
    elif page == "💊 Medications":
        show_medications_generator()
    elif page == "🎯 Outcomes":
        show_outcomes_generator()
    elif page == "📍 Geographic Data (LSOA/IMD)":
        show_geographic_generator()
    elif page == "🔗 Combine Tables":
        show_combine_tables_generator()

def show_parameters_generator():
    """Generate study parameters code"""
    st.header("📊 Study Parameters Generator")
    st.markdown("""
    Define the key temporal parameters for your study. These dates will be used
    throughout your pipeline to filter data and define eligibility windows.
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Study Period")
        cohort_start = st.date_input(
            "Cohort Entry Start Date",
            value=date(2020, 1, 1),
            help="First date when patients can enter the cohort"
        )
        cohort_end = st.date_input(
            "Cohort Entry End Date",
            value=date(2020, 12, 31),
            help="Last date when patients can enter the cohort"
        )

    with col2:
        st.subheader("Follow-up & Production")
        follow_up_end = st.date_input(
            "Follow-up End Date",
            value=date(2021, 12, 31),
            help="End of follow-up period for outcome ascertainment"
        )
        production_date = st.date_input(
            "Production Date",
            value=date.today(),
            help="Date when the analysis is being run"
        )

    if st.button("Generate Parameters Code", type="primary"):
        code = generate_parameters_code(
            cohort_start.strftime('%Y-%m-%d'),
            cohort_end.strftime('%Y-%m-%d'),
            follow_up_end.strftime('%Y-%m-%d'),
            production_date.strftime('%Y-%m-%d')
        )

        st.success("✅ Code generated successfully!")
        st.code(code, language="python")

        st.download_button(
            label="📥 Download parameters.ipynb",
            data=code,
            file_name="parameters.ipynb",
            mime="text/plain"
        )

def show_demographics_generator():
    """Generate demographics and cohort setup code"""
    st.header("👥 Demographics & Cohort Setup Generator")
    st.markdown("""
    Generate code to create your base cohort with demographic information
    (sex, date of birth, ethnicity, etc.) from curated assets.
    """)

    st.subheader("Configuration")

    include_valid_nhs = st.checkbox(
        "Include valid NHS number flag",
        value=True,
        help="Filter for valid NHS numbers"
    )

    demographic_fields = st.multiselect(
        "Select demographic fields to include:",
        ["sex", "date_of_birth", "ethnicity_5_group", "death_flag", "date_of_death"],
        default=["sex", "date_of_birth", "ethnicity_5_group", "death_flag", "date_of_death"],
        help="Choose which demographic fields to include in your cohort"
    )

    output_table_name = st.text_input(
        "Output table name:",
        value="cohort_demographics",
        help="Name for the saved cohort table"
    )

    if st.button("Generate Demographics Code", type="primary"):
        code = generate_demographics_code(
            include_valid_nhs=include_valid_nhs,
            demographic_fields=demographic_fields,
            output_table_name=output_table_name
        )

        st.success("✅ Code generated successfully!")
        st.code(code, language="python")

        st.download_button(
            label="📥 Download notebook",
            data=code,
            file_name=f"{output_table_name}.py",
            mime="text/plain"
        )

def show_data_checks_generator():
    """Generate data quality checks code"""
    st.header("🔍 Data Quality Checks Generator")
    st.markdown("""
    Generate code to evaluate data quality and completeness across archive versions
    for the datasets you plan to use in your analysis.
    """)

    st.subheader("Configuration")

    available_datasets = [
        "gdppr", "hes_apc", "hes_op", "hes_ae", "hes_cc",
        "deaths", "primary_care_meds", "chess", "sgss",
        "vaccine_status", "ssnap", "sus"
    ]

    selected_datasets = st.multiselect(
        "Select datasets to check:",
        available_datasets,
        default=["gdppr", "hes_apc", "deaths"],
        help="Choose which datasets you plan to use in your pipeline"
    )

    include_visualizations = st.checkbox(
        "Include data quality visualizations",
        value=True,
        help="Generate plots showing data coverage and completeness"
    )

    figsize = st.slider(
        "Figure size (for visualizations):",
        min_value=10,
        max_value=30,
        value=20,
        help="Adjust the size of generated plots"
    )

    if st.button("Generate Data Checks Code", type="primary"):
        code = generate_data_checks_code(
            datasets=selected_datasets,
            include_viz=include_visualizations,
            figsize=figsize
        )

        st.success("✅ Code generated successfully!")
        st.code(code, language="python")

        st.download_button(
            label="📥 Download notebook",
            data=code,
            file_name="D01-data_checks.py",
            mime="text/plain"
        )

def show_prior_condition_generator():
    """Generate prior condition identification code"""
    st.header("📅 Prior Conditions/Events Generator")
    st.markdown("""
    Generate code to identify conditions or events that occurred **before** your
    study start date. This uses codelists to search GDPPR and HES data.
    """)

    st.subheader("Condition Configuration")

    condition_name = st.text_input(
        "Condition/Event Name:",
        value="prior_mi",
        help="Name of the condition (e.g., prior_mi, prior_stroke, diabetes)"
    )

    col1, col2 = st.columns(2)

    with col1:
        snomed_codelist_path = st.text_input(
            "SNOMED Codelist Path:",
            value=f"./codelists/{condition_name}_snomed.csv",
            help="Path to CSV file containing SNOMED-CT codes"
        )

    with col2:
        icd10_codelist_path = st.text_input(
            "ICD-10 Codelist Path:",
            value=f"./codelists/{condition_name}_icd10.csv",
            help="Path to CSV file containing ICD-10 codes"
        )

    st.subheader("Data Sources")

    use_gdppr = st.checkbox("Use GDPPR (Primary Care)", value=True)
    use_hes_apc = st.checkbox("Use HES APC (Hospital Episodes)", value=True)

    st.subheader("Date Range")

    date_range_option = st.selectbox(
        "Prior event date range:",
        ["From birth to cohort start", "Custom date range"],
        help="Define when to look for prior conditions"
    )

    if date_range_option == "Custom date range":
        lookback_years = st.number_input(
            "Years to look back from cohort start:",
            min_value=1,
            max_value=50,
            value=10
        )
    else:
        lookback_years = None

    input_cohort_name = st.text_input(
        "Input cohort table name:",
        value="cohort_demographics"
    )

    output_cohort_name = st.text_input(
        "Output cohort table name:",
        value=f"cohort_{condition_name}"
    )

    if st.button("Generate Prior Condition Code", type="primary"):
        code = generate_prior_condition_code(
            condition_name=condition_name,
            snomed_codelist_path=snomed_codelist_path,
            icd10_codelist_path=icd10_codelist_path,
            use_gdppr=use_gdppr,
            use_hes_apc=use_hes_apc,
            lookback_years=lookback_years,
            input_cohort_name=input_cohort_name,
            output_cohort_name=output_cohort_name
        )

        st.success("✅ Code generated successfully!")
        st.code(code, language="python")

        st.download_button(
            label="📥 Download notebook",
            data=code,
            file_name=f"D05-{condition_name}.py",
            mime="text/plain"
        )

def show_index_event_generator():
    """Generate index event identification code"""
    st.header("⚡ Index Events Generator")
    st.markdown("""
    Generate code to identify **index events** that occur during your study period.
    These are typically the primary events of interest (e.g., first MI, first stroke).
    """)

    st.subheader("Event Configuration")

    event_name = st.text_input(
        "Event Name:",
        value="index_mi",
        help="Name of the index event (e.g., index_mi, index_stroke)"
    )

    col1, col2 = st.columns(2)

    with col1:
        snomed_codelist_path = st.text_input(
            "SNOMED Codelist Path:",
            value=f"./codelists/incident_{event_name.replace('index_', '')}_snomed.csv",
            help="Path to CSV file containing SNOMED-CT codes"
        )

    with col2:
        icd10_codelist_path = st.text_input(
            "ICD-10 Codelist Path:",
            value=f"./codelists/incident_{event_name.replace('index_', '')}_icd10.csv",
            help="Path to CSV file containing ICD-10 codes"
        )

    st.subheader("Event Selection Criteria")

    event_selection = st.radio(
        "Which event to capture:",
        ["First event during study period", "Last event during study period", "All events"],
        help="Choose how to handle multiple events for the same patient"
    )

    hes_diagnosis_position = st.selectbox(
        "HES diagnosis position filter:",
        ["Primary diagnosis only (position = 1)", "Any diagnosis position", "Positions 1-2"],
        help="For HES data, specify which diagnosis positions to consider"
    )

    input_cohort_name = st.text_input(
        "Input cohort table name:",
        value="cohort_prior_mi"
    )

    output_cohort_name = st.text_input(
        "Output cohort table name:",
        value=f"cohort_{event_name}"
    )

    if st.button("Generate Index Event Code", type="primary"):
        code = generate_index_event_code(
            event_name=event_name,
            snomed_codelist_path=snomed_codelist_path,
            icd10_codelist_path=icd10_codelist_path,
            event_selection=event_selection,
            hes_diagnosis_position=hes_diagnosis_position,
            input_cohort_name=input_cohort_name,
            output_cohort_name=output_cohort_name
        )

        st.success("✅ Code generated successfully!")
        st.code(code, language="python")

        st.download_button(
            label="📥 Download notebook",
            data=code,
            file_name=f"D06-{event_name}.py",
            mime="text/plain"
        )

def show_measurements_generator():
    """Generate measurements extraction code"""
    st.header("📏 Measurements Extraction Generator")
    st.markdown("""
    Generate code to extract clinical measurements (BMI, height, weight, BP, etc.)
    from primary care data, finding values closest to your target date.
    """)

    st.subheader("Measurement Configuration")

    num_measurements = st.number_input(
        "Number of measurements to extract:",
        min_value=1,
        max_value=10,
        value=3
    )

    measurements_config = []

    for i in range(num_measurements):
        st.markdown(f"**Measurement {i+1}**")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            measure_name = st.text_input(
                "Name:",
                value=["bmi", "height", "weight"][i] if i < 3 else f"measurement_{i+1}",
                key=f"measure_name_{i}"
            )

        with col2:
            codelist_path = st.text_input(
                "Codelist path:",
                value=f"./codelists/{measure_name}_snomed.csv",
                key=f"codelist_{i}"
            )

        with col3:
            min_value = st.number_input(
                "Min value:",
                value=[10, 50, 25][i] if i < 3 else 0,
                key=f"min_{i}"
            )

        with col4:
            max_value = st.number_input(
                "Max value:",
                value=[270, 275, 650][i] if i < 3 else 1000,
                key=f"max_{i}"
            )

        measurements_config.append({
            "name": measure_name,
            "codelist_path": codelist_path,
            "min_value": min_value,
            "max_value": max_value
        })

    st.subheader("Temporal Configuration")

    col1, col2 = st.columns(2)

    with col1:
        lookback_years = st.number_input(
            "Years to look back:",
            min_value=0,
            max_value=20,
            value=2,
            help="How many years before the target date to search"
        )

    with col2:
        lookforward_days = st.number_input(
            "Days to look forward:",
            min_value=0,
            max_value=365,
            value=90,
            help="How many days after the target date to search"
        )

    target_date_column = st.text_input(
        "Target date column:",
        value="index_mi_date",
        help="Column name containing the reference date for each patient"
    )

    input_cohort_name = st.text_input(
        "Input cohort table name:",
        value="cohort_filtered"
    )

    output_table_name = st.text_input(
        "Output table name:",
        value="cohort_measures"
    )

    if st.button("Generate Measurements Code", type="primary"):
        code = generate_measurements_code(
            measurements_config=measurements_config,
            lookback_years=lookback_years,
            lookforward_days=lookforward_days,
            target_date_column=target_date_column,
            input_cohort_name=input_cohort_name,
            output_table_name=output_table_name
        )

        st.success("✅ Code generated successfully!")
        st.code(code, language="python")

        st.download_button(
            label="📥 Download notebook",
            data=code,
            file_name="D09a-measurements.py",
            mime="text/plain"
        )

def show_comorbidities_generator():
    """Generate comorbidities identification code"""
    st.header("🩺 Comorbidities Generator")
    st.markdown("""
    Generate code to identify comorbidities from GDPPR and HES data. This looks for
    conditions present **before** your target date (e.g., before index event).
    """)

    st.subheader("Comorbidity Configuration")

    num_comorbidities = st.number_input(
        "Number of comorbidities to identify:",
        min_value=1,
        max_value=20,
        value=2
    )

    comorbidities_config = []

    for i in range(num_comorbidities):
        st.markdown(f"**Comorbidity {i+1}**")
        col1, col2, col3 = st.columns(3)

        with col1:
            comorb_name = st.text_input(
                "Name:",
                value=["diabetes", "hypertension"][i] if i < 2 else f"comorbidity_{i+1}",
                key=f"comorb_name_{i}"
            )

        with col2:
            snomed_path = st.text_input(
                "SNOMED codelist:",
                value=f"./codelists/{comorb_name}_snomed.csv",
                key=f"snomed_comorb_{i}"
            )

        with col3:
            icd10_path = st.text_input(
                "ICD-10 codelist:",
                value=f"./codelists/{comorb_name}_icd10.csv",
                key=f"icd10_comorb_{i}"
            )

        comorbidities_config.append({
            "name": comorb_name,
            "snomed_path": snomed_path,
            "icd10_path": icd10_path
        })

    st.subheader("Temporal Configuration")

    date_range_option = st.selectbox(
        "Date range for comorbidity identification:",
        ["From birth to index event", "From birth to day before index event"],
        help="Define when to look for comorbidities"
    )

    target_date_column = st.text_input(
        "Target date column:",
        value="index_mi_date",
        help="Column name containing the reference date (e.g., index event date)"
    )

    input_cohort_name = st.text_input(
        "Input cohort table name:",
        value="cohort_filtered"
    )

    output_table_name = st.text_input(
        "Output table name:",
        value="cohort_comorbs"
    )

    if st.button("Generate Comorbidities Code", type="primary"):
        code = generate_comorbidities_code(
            comorbidities_config=comorbidities_config,
            date_range_option=date_range_option,
            target_date_column=target_date_column,
            input_cohort_name=input_cohort_name,
            output_table_name=output_table_name
        )

        st.success("✅ Code generated successfully!")
        st.code(code, language="python")

        st.download_button(
            label="📥 Download notebook",
            data=code,
            file_name="D09b-comorbidities.py",
            mime="text/plain"
        )

def show_medications_generator():
    """Generate medications extraction code"""
    st.header("💊 Medications Generator")
    st.markdown("""
    Generate code to extract medication prescriptions from primary care data using
    BNF (British National Formulary) codes.
    """)

    st.subheader("Medication Configuration")

    num_medications = st.number_input(
        "Number of medication classes to extract:",
        min_value=1,
        max_value=15,
        value=2
    )

    medications_config = []

    for i in range(num_medications):
        st.markdown(f"**Medication Class {i+1}**")
        col1, col2 = st.columns(2)

        with col1:
            med_name = st.text_input(
                "Medication name:",
                value=["antihypertensives", "insulin"][i] if i < 2 else f"medication_{i+1}",
                key=f"med_name_{i}"
            )

        with col2:
            bnf_codelist_path = st.text_input(
                "BNF codelist path:",
                value=f"./codelists/{med_name}_bnf.csv",
                key=f"bnf_path_{i}"
            )

        medications_config.append({
            "name": med_name,
            "bnf_path": bnf_codelist_path
        })

    st.subheader("Temporal Configuration")

    date_range_option = st.selectbox(
        "Prescription date range:",
        [
            "From birth to index event",
            "From 2 years before birth to index event",
            "Custom range"
        ],
        help="Define when to look for prescriptions"
    )

    if date_range_option == "Custom range":
        col1, col2 = st.columns(2)
        with col1:
            lookback_years = st.number_input("Years to look back:", value=5)
        with col2:
            lookforward_days = st.number_input("Days after index event:", value=0)
    else:
        lookback_years = None
        lookforward_days = None

    event_to_capture = st.radio(
        "Which prescription to capture:",
        ["Last prescription before index event", "First prescription", "All prescriptions"],
        help="Choose which prescription event to keep per patient"
    )

    target_date_column = st.text_input(
        "Target date column:",
        value="index_mi_date"
    )

    input_cohort_name = st.text_input(
        "Input cohort table name:",
        value="cohort_filtered"
    )

    output_table_name = st.text_input(
        "Output table name:",
        value="cohort_medications"
    )

    if st.button("Generate Medications Code", type="primary"):
        code = generate_medications_code(
            medications_config=medications_config,
            date_range_option=date_range_option,
            lookback_years=lookback_years,
            lookforward_days=lookforward_days,
            event_to_capture=event_to_capture,
            target_date_column=target_date_column,
            input_cohort_name=input_cohort_name,
            output_table_name=output_table_name
        )

        st.success("✅ Code generated successfully!")
        st.code(code, language="python")

        st.download_button(
            label="📥 Download notebook",
            data=code,
            file_name="D09c-medications.py",
            mime="text/plain"
        )

def show_outcomes_generator():
    """Generate outcomes identification code"""
    st.header("🎯 Outcomes Generator")
    st.markdown("""
    Generate code to identify outcomes that occur **after** the index event during
    the follow-up period. Useful for procedures, complications, or subsequent events.
    """)

    st.subheader("Outcome Configuration")

    num_outcomes = st.number_input(
        "Number of outcomes to identify:",
        min_value=1,
        max_value=15,
        value=2
    )

    outcomes_config = []

    for i in range(num_outcomes):
        st.markdown(f"**Outcome {i+1}**")
        col1, col2, col3 = st.columns(3)

        with col1:
            outcome_name = st.text_input(
                "Outcome name:",
                value=["post_mi_pci", "post_mi_cabg"][i] if i < 2 else f"outcome_{i+1}",
                key=f"outcome_name_{i}"
            )

        with col2:
            coding_system = st.selectbox(
                "Coding system:",
                ["OPCS-4", "ICD-10", "SNOMED-CT"],
                key=f"coding_{i}"
            )

        with col3:
            codelist_path = st.text_input(
                "Codelist path:",
                value=f"./codelists/{outcome_name}_{coding_system.lower().replace('-', '')}.csv",
                key=f"outcome_codelist_{i}"
            )

        data_source = st.selectbox(
            "Data source:",
            ["HES APC Procedure", "HES APC Diagnosis", "GDPPR", "Deaths"],
            key=f"source_{i}"
        )

        outcomes_config.append({
            "name": outcome_name,
            "coding_system": coding_system,
            "codelist_path": codelist_path,
            "data_source": data_source
        })

    st.subheader("Temporal Configuration")

    follow_up_start = st.selectbox(
        "Follow-up start:",
        ["Day after index event", "Same day as index event", "Custom days after"],
        help="When does follow-up for outcomes begin?"
    )

    if follow_up_start == "Custom days after":
        start_offset_days = st.number_input("Days after index event:", value=1)
    else:
        start_offset_days = 1 if follow_up_start == "Day after index event" else 0

    follow_up_end = st.selectbox(
        "Follow-up end:",
        ["Follow-up end date", "Earlier of death or follow-up end", "Custom period"],
        help="When does follow-up end?"
    )

    event_to_capture = st.radio(
        "Which outcome event to capture:",
        ["First occurrence", "Last occurrence", "All occurrences"],
        help="Choose how to handle multiple outcome events per patient"
    )

    target_date_column = st.text_input(
        "Index event date column:",
        value="index_mi_date"
    )

    input_cohort_name = st.text_input(
        "Input cohort table name:",
        value="cohort_filtered"
    )

    output_table_name = st.text_input(
        "Output table name:",
        value="cohort_outcomes"
    )

    if st.button("Generate Outcomes Code", type="primary"):
        code = generate_outcomes_code(
            outcomes_config=outcomes_config,
            follow_up_start=follow_up_start,
            start_offset_days=start_offset_days,
            follow_up_end=follow_up_end,
            event_to_capture=event_to_capture,
            target_date_column=target_date_column,
            input_cohort_name=input_cohort_name,
            output_table_name=output_table_name
        )

        st.success("✅ Code generated successfully!")
        st.code(code, language="python")

        st.download_button(
            label="📥 Download notebook",
            data=code,
            file_name="D10-outcomes.py",
            mime="text/plain"
        )

def show_geographic_generator():
    """Generate geographic data extraction code"""
    st.header("📍 Geographic Data (LSOA/IMD) Generator")
    st.markdown("""
    Generate code to extract Lower Super Output Area (LSOA), region, and Index of
    Multiple Deprivation (IMD) information for your cohort.
    """)

    st.subheader("Configuration")

    target_date_column = st.text_input(
        "Target date column:",
        value="index_mi_date",
        help="Reference date to find LSOA closest in time"
    )

    col1, col2 = st.columns(2)

    with col1:
        lookback_years = st.number_input(
            "Years to look back:",
            min_value=0,
            max_value=10,
            value=1,
            help="How many years before target date to search for LSOA"
        )

    with col2:
        lookforward_days = st.number_input(
            "Days to look forward:",
            min_value=0,
            max_value=365,
            value=90,
            help="How many days after target date to search for LSOA"
        )

    st.subheader("Data Source Priority")

    st.markdown("When multiple LSOA records exist, prioritize sources in this order:")

    source_priority = []
    sources = ["gdppr", "hes_apc", "hes_op", "hes_ae"]

    for i, source in enumerate(sources, 1):
        priority = st.number_input(
            f"{source.upper()} priority:",
            min_value=1,
            max_value=len(sources),
            value=i,
            key=f"priority_{source}"
        )
        source_priority.append((source, priority))

    st.subheader("Mapping Files")

    imd_mapping_path = st.text_input(
        "LSOA to IMD mapping file:",
        value="./mapping_files/lsoa11_imd19_OSGB1936.csv",
        help="CSV file mapping LSOA codes to IMD deciles"
    )

    region_mapping_path = st.text_input(
        "LSOA to Region mapping file:",
        value="./mapping_files/lsoa11_buasd11_bua11_rgn11_best_fit_lookup_england_wales.csv",
        help="CSV file mapping LSOA codes to regions"
    )

    input_cohort_name = st.text_input(
        "Input cohort table name:",
        value="cohort_index_mi"
    )

    output_table_name = st.text_input(
        "Output table name:",
        value="cohort_lsoa_imd_region"
    )

    if st.button("Generate Geographic Code", type="primary"):
        code = generate_geographic_code(
            target_date_column=target_date_column,
            lookback_years=lookback_years,
            lookforward_days=lookforward_days,
            source_priority=source_priority,
            imd_mapping_path=imd_mapping_path,
            region_mapping_path=region_mapping_path,
            input_cohort_name=input_cohort_name,
            output_table_name=output_table_name
        )

        st.success("✅ Code generated successfully!")
        st.code(code, language="python")

        st.download_button(
            label="📥 Download notebook",
            data=code,
            file_name="D07-lsoa_region_imd.py",
            mime="text/plain"
        )

def show_combine_tables_generator():
    """Generate combine tables code"""
    st.header("🔗 Combine Tables Generator")
    st.markdown("""
    Generate code to combine all your feature tables into a final cohort dataset.
    This performs left joins to merge demographics, comorbidities, measurements,
    medications, and outcomes into one table.
    """)

    st.subheader("Configuration")

    num_tables = st.number_input(
        "Number of tables to combine:",
        min_value=2,
        max_value=20,
        value=6,
        help="How many feature tables to join together"
    )

    table_names = []

    st.markdown("**Tables to combine (in order):**")

    for i in range(num_tables):
        default_names = [
            "cohort_filtered",
            "cohort_measures",
            "cohort_comorbs",
            "cohort_medications",
            "cohort_covid_infection",
            "cohort_outcomes"
        ]

        table_name = st.text_input(
            f"Table {i+1}:",
            value=default_names[i] if i < len(default_names) else f"cohort_table_{i+1}",
            key=f"table_{i}",
            help="Name of the table to include in the final cohort"
        )
        table_names.append(table_name)

    output_table_name = st.text_input(
        "Final output table name:",
        value="cohort_final",
        help="Name for the combined final cohort table"
    )

    include_row_count = st.checkbox(
        "Include row count validation",
        value=True,
        help="Verify that all joins maintain the expected number of patients"
    )

    if st.button("Generate Combine Tables Code", type="primary"):
        code = generate_combine_tables_code(
            table_names=table_names,
            output_table_name=output_table_name,
            include_row_count=include_row_count
        )

        st.success("✅ Code generated successfully!")
        st.code(code, language="python")

        st.download_button(
            label="📥 Download notebook",
            data=code,
            file_name="D11-combine_tables.py",
            mime="text/plain"
        )

if __name__ == "__main__":
    main()
