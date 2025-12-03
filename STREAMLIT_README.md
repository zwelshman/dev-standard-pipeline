# Streamlit Code Generator for Health Data Science Pipeline

## Overview

This Streamlit application helps users generate customized PySpark code for various aspects of their health data science project pipelines. It's based on the **BHFDSC Standard Pipeline** template and follows best practices for cohort construction using NHS datasets (GDPPR, HES, etc.).

## Features

The code generator supports creating notebooks for:

### 📊 **Study Parameters**
- Define temporal parameters (cohort entry dates, follow-up periods)
- Set production and archive dates

### 👥 **Demographics & Cohort Setup**
- Create base cohort with demographic information
- Include sex, date of birth, ethnicity, death flags
- Configure NHS number validation

### 🔍 **Data Quality Checks**
- Generate data quality evaluation code
- Check coverage and completeness across archive versions
- Visualize data quality metrics

### 📅 **Prior Conditions/Events**
- Identify conditions that occurred before study start
- Use SNOMED-CT and ICD-10 codelists
- Search GDPPR (primary care) and HES (hospital) data
- Configurable lookback periods

### ⚡ **Index Events**
- Identify primary events during the study period
- Support for first/last event selection
- Flexible HES diagnosis position filtering

### 📏 **Measurements Extraction**
- Extract clinical measurements (BMI, height, weight, BP, etc.)
- Find values closest to target date
- Configure min/max value ranges
- Customizable temporal windows

### 🩺 **Comorbidities**
- Identify multiple comorbidities from medical records
- Use codelists across SNOMED-CT and ICD-10
- Flexible date range configuration

### 💊 **Medications**
- Extract prescription records using BNF codes
- Support for multiple medication classes
- Configurable temporal windows
- Last/first prescription selection

### 🎯 **Outcomes**
- Identify outcomes after index events
- Support for procedures (OPCS-4), diagnoses (ICD-10)
- Flexible follow-up periods
- Handle censoring (death, end of follow-up)

### 📍 **Geographic Data**
- Extract LSOA (Lower Super Output Area)
- Map to IMD (Index of Multiple Deprivation)
- Include regional information
- Configurable data source priority

### 🔗 **Combine Tables**
- Merge all feature tables into final cohort
- Automated left joins on person_id
- Row count validation

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Install Dependencies

```bash
pip install -r streamlit_requirements.txt
```

## Usage

### Starting the Application

From the repository root directory, run:

```bash
streamlit run streamlit_app.py
```

The application will open in your default web browser at `http://localhost:8501`.

### Generating Code

1. **Select a generator** from the sidebar navigation
2. **Configure parameters** using the interactive forms:
   - Enter codelist paths
   - Set date ranges
   - Choose data sources
   - Define table names
3. **Click "Generate Code"** button
4. **Review the generated code** in the output panel
5. **Download the code** using the download button

### Example Workflow

Here's a typical workflow for creating a new pipeline:

1. **Start with Study Parameters** - Define your study dates
2. **Demographics Setup** - Create your base cohort
3. **Data Quality Checks** - Validate data coverage
4. **Prior Conditions** - Identify baseline characteristics
5. **Index Events** - Define your primary outcome
6. **Extract Features**:
   - Measurements (BMI, BP, etc.)
   - Comorbidities
   - Medications
7. **Geographic Data** - Add LSOA/IMD information
8. **Outcomes** - Identify follow-up events
9. **Combine Tables** - Merge everything into final cohort

## Generated Code Structure

The generated code follows these patterns:

### Imports and Configuration
```python
%run ./project_config
%run ./parameters
from pyspark.sql import functions as f
from functions import load_table, save_table, read_csv_file
```

### Load Data
```python
cohort = load_table('cohort_demographics')
gdppr = load_table('gdppr', method='gdppr')
```

### Prepare Codelists
```python
dict_codelists_snomed = {
    "condition_name": "./codelists/condition_snomed.csv"
}
codelist_snomed = read_csv_file(codelist_path)
```

### Data Processing
- Prepare datasets (select columns, add metadata)
- Define temporal windows
- Perform code matching (broadcast joins)
- Filter by date ranges
- Aggregate using Window functions
- Pivot wide (one row per person)

### Save and Display
```python
save_table(output_table, 'table_name')
display(output_table.limit(100))
```

## Customization Tips

### Modifying Generated Code

The generated code is meant to be a starting point. You can customize:

- **Column names**: Update field names to match your data
- **Codelists**: Add or remove codelists
- **Date ranges**: Adjust temporal windows
- **Aggregation logic**: Modify Window functions
- **Data sources**: Add additional datasets

### Adding Comments

The generated code includes inline comments explaining each step. Add your own comments to document:
- Study-specific logic
- Assumptions and decisions
- Data quality notes

### Best Practices

1. **Test incrementally**: Run each section separately
2. **Check row counts**: Validate after joins and filters
3. **Inspect intermediate tables**: Use `display()` to check data
4. **Save frequently**: Use `save_table()` to persist results
5. **Document assumptions**: Add comments for study-specific choices

## File Outputs

Generated code can be saved as:

- **Python scripts** (.py) - For Databricks notebooks
- **Plain text** (.txt) - For copying into existing notebooks

## Integration with Pipeline

### Using Generated Code in Databricks

1. **Create a new notebook** in your Databricks workspace
2. **Copy the generated code** or upload the downloaded file
3. **Update paths** if necessary (codelists, mapping files)
4. **Run the notebook** cell by cell
5. **Verify outputs** using `display()` and `count()`

### Codelists

Ensure your codelists are in the correct format:

```csv
code,term
I21.0,Acute transmural myocardial infarction of anterior wall
I21.1,Acute transmural myocardial infarction of inferior wall
```

### Table Directory

Make sure your `table_directory.json` is configured with the correct database and table names:

```json
{
  "gdppr": {
    "database": "dars_nic_391419_j3w9t_collab",
    "table_name": "gdppr_dars_nic_391419_j3w9t_archive",
    "archive_date": "2024-10-24"
  }
}
```

## Troubleshooting

### Common Issues

**Import errors**
- Ensure `functions/` module is in your Python path
- Check that all function modules exist

**Table not found**
- Verify `table_directory.json` is configured
- Check database permissions
- Confirm archive dates match available data

**Codelist errors**
- Verify CSV file paths are correct
- Check CSV format (should have 'code' column)
- Ensure codelists are in UTF-8 encoding

**Join issues**
- Verify 'person_id' column exists in all tables
- Check for duplicate rows before joins
- Use `.distinct()` if needed

### Getting Help

- Review generated code comments
- Check function docstrings in `functions/` modules
- Refer to the main repository README
- Consult BHFDSC documentation

## Architecture

### Application Structure

```
streamlit_app.py          # Main Streamlit application
code_generators.py        # Code generation functions
streamlit_requirements.txt # Python dependencies
STREAMLIT_README.md       # This file
```

### Code Generator Functions

Located in `code_generators.py`:

- `generate_parameters_code()`
- `generate_demographics_code()`
- `generate_data_checks_code()`
- `generate_prior_condition_code()`
- `generate_index_event_code()`
- `generate_measurements_code()`
- `generate_comorbidities_code()`
- `generate_medications_code()`
- `generate_outcomes_code()`
- `generate_geographic_code()`
- `generate_combine_tables_code()`

Each function takes configuration parameters and returns formatted Python code as a string.

## Contributing

To add new generators:

1. **Create a generator function** in `code_generators.py`:
   ```python
   def generate_new_feature_code(param1, param2):
       code = f"""
       # Generated code here
       """
       return code
   ```

2. **Add UI function** in `streamlit_app.py`:
   ```python
   def show_new_feature_generator():
       st.header("New Feature Generator")
       # Add input widgets
       if st.button("Generate Code"):
           code = generate_new_feature_code(params)
           st.code(code)
   ```

3. **Update navigation** in `main()` function

4. **Test thoroughly** with different configurations

## License

This tool is part of the BHFDSC Standard Pipeline project. Please refer to the main repository for license information.

## Citation

When using code generated by this tool, cite:

"Data curation was conducted using the BHF Data Science Centre standard pipeline (British Heart Foundation Data Science Centre at Health Data Research UK), available at https://github.com/BHFDSC/standard-pipeline"

## Version History

- **v1.0.0** - Initial release with support for all major pipeline components

## Support

For issues or questions:
- Check the Troubleshooting section above
- Review the main pipeline README
- Consult your Health Data Science team
- Refer to NHS Digital data documentation

---

**Note**: This is a code generation tool. Always review, test, and adapt generated code to match your specific research question and study protocol.
