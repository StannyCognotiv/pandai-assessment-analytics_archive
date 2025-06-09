# Integration Plan: Unified PDF Generator Modules

## 1. Introduction

This document outlines the plan to integrate the new unified PDF generator modules ([`section_one_unified.py`](pandai-assessment-analytics/app/pdf_generator/section_one_unified.py) and [`section_two_unified.py`](pandai-assessment-analytics/app/pdf_generator/section_two_unified.py)) into the `pandai-assessment-analytics` codebase. These modules leverage a YAML-based i18n system ([`translations.yaml`](pandai-assessment-analytics/app/pdf_generator/translations.yaml) and [`i18n_utils.py`](pandai-assessment-analytics/app/utils/i18n_utils.py)). The goal is to achieve this integration with minimal changes to the rest of the application.

## 2. Identifying Call Sites

The original language-specific PDF generation functions (`get_section1_figures`, `get_section2_figures`) are primarily called from:

*   **English Reports:**
    *   File: `pandai-assessment-analytics/app/analysis/orchestrator.py`
    *   Method: `AnalysisOrchestrator.orchestrate_analysis()`
    *   Imports:
        *   `from pdf_generator.section_one import get_section1_figures`
        *   `from pdf_generator.section_two import get_section2_figures`
*   **Vietnamese Reports:**
    *   File: `pandai-assessment-analytics/app/analysis/orchestrator_viet.py`
    *   Method: `AnalysisOrchestratorViet.orchestrate_analysis()`
    *   Imports:
        *   `from pdf_generator.section_one_viet import get_section1_figures`
        *   `from pdf_generator.section_two_viet import get_section2_figures`

The selection between `orchestrator.py` and `orchestrator_viet.py` (and thus the language) likely happens upstream, possibly in `pandai-assessment-analytics/app/main.py` or a similar request routing/handling mechanism.

## 3. Integration Strategy

The core of the strategy is to consolidate the logic from `orchestrator.py` and `orchestrator_viet.py` into a single, unified orchestrator module. This unified orchestrator will then use the new `_unified.py` PDF generation modules.

### 3.1. Language Code Determination

*   The application already has a mechanism to differentiate between English and Vietnamese report requests, as evidenced by the separate orchestrator files.
*   This existing mechanism should be leveraged to determine a `language_code` (e.g., `'en'` or `'vi'`) for each report generation request.
*   This `language_code` will be passed to the unified orchestrator.

### 3.2. Loading Translations

*   The `load_translations()` function from `pandai-assessment-analytics/app/utils/i18n_utils.py` needs to be called to load the translations from `pandai-assessment-analytics/app/pdf_generator/translations.yaml`.
*   **Recommendation:** Load translations once when the application starts or, if more dynamic loading is preferred, once per report generation request *before* the main processing begins.
    *   A simple approach is to load it within the `__init__` method of the unified orchestrator class, after it receives the `language_code`.
    *   Alternatively, it can be loaded in `pandai-assessment-analytics/app/main.py` and the resulting `translations_data` dictionary can be passed down.
*   The `translations_data` dictionary will then be passed as an argument to the `get_section1_figures` and `get_section2_figures` functions in the `_unified.py` modules.

### 3.3. Modifying Imports and Function Calls

1.  **Unify Orchestrators:**
    *   Merge the functionality of `pandai-assessment-analytics/app/analysis/orchestrator_viet.py` into `pandai-assessment-analytics/app/analysis/orchestrator.py`.
    *   The unified `AnalysisOrchestrator` class should accept `language_code` (and potentially `translations_data`) in its `__init__` method.
    *   The main difference between the two orchestrators currently is the report template file path (`"static/report_template.docx"` vs `"static/report_template_vietnamese.docx"`) and the specific PDF generator modules imported. The template path will also need to be selected based on `language_code`.

2.  **Update Imports in the Unified Orchestrator:**
    *   Remove old imports:
        ```python
        # from analysis.section_one import generate_section_one # This is for data, not PDF figures
        # from analysis.section_two import generate_section_two # This is for data, not PDF figures
        # from pdf_generator.section_one import get_section1_figures # OLD
        # from pdf_generator.section_two import get_section2_figures # OLD
        ```
    *   Add new imports:
        ```python
        from app.pdf_generator.section_one_unified import get_section1_figures
        from app.pdf_generator.section_two_unified import get_section2_figures
        from app.utils.i18n_utils import load_translations # If loading here
        # Define TRANSLATIONS_FILE_PATH
        TRANSLATIONS_FILE_PATH = "app/pdf_generator/translations.yaml"
        ```

3.  **Update Function Calls:**
    *   The `get_section1_figures` and `get_section2_figures` functions in the `_unified.py` modules expect `language_code` and `translations` arguments.
    *   **Example (within the unified `AnalysisOrchestrator.orchestrate_analysis`):**

        ```python
        # Assuming self.language_code and self.translations_data are set in __init__
        # self.translations_data = load_translations(TRANSLATIONS_FILE_PATH)

        # ... existing data preparation ...
        # section_one_dict = generate_section_one(user_df)
        # section_one_dict_clean = replace_nan_with_none(section_one_dict)

        section_one_figures, section_one_dict_updated = get_section1_figures(
            data=section_one_dict_clean,
            language_code=self.language_code,
            translations=self.translations_data
        )
        # convert_figs_to_png(section_one_figures, ...)

        # ...
        # section_two_dict = generate_section_two(df)
        # ...

        section_two_figures = get_section2_figures(
            data=section_two_dict,
            user_id=res["user_id"], # Assuming 'res' is from the loop over students_result
            language_code=self.language_code,
            translations=self.translations_data
        )
        # convert_figs_to_png(section_two_figures, ...)
        ```

4.  **Select Report Template:**
    *   The call to `generate_single_report` needs to use the correct template based on language:
        ```python
        report_template_path = "static/report_template_vietnamese.docx" if self.language_code == 'vi' else "static/report_template.docx"
        user_report_path = generate_single_report(
            # ... other args ...
            report_template_path,
            # ... other args ...
        )
        ```

## 4. Minimizing Changes

This strategy aims to minimize changes by:

*   **Consolidating Logic:** Merging two similar orchestrator files reduces redundancy.
*   **Localizing i18n:** Internationalization concerns (loading translations, passing language codes) are primarily handled within the unified orchestrator and the already-prepared `_unified.py` modules.
*   **Reusing Core Logic:** The underlying data generation functions (e.g., `generate_section_one` from `analysis.section_one`) remain unchanged.
*   **No Change to `_unified.py` modules:** These modules are already designed to accept the necessary i18n parameters.

## 5. Proposed Files for Modification

The primary files requiring modification are:

1.  **`pandai-assessment-analytics/app/analysis/orchestrator.py`:**
    *   This will become the single, unified orchestrator.
    *   It will need to accept `language_code`.
    *   It will load/receive `translations_data`.
    *   It will import from `section_one_unified.py` and `section_two_unified.py`.
    *   It will pass `language_code` and `translations_data` to `get_sectionN_figures`.
    *   It will select the correct `.docx` template based on `language_code`.

2.  **`pandai-assessment-analytics/app/main.py` (or equivalent entry point):**
    *   This file (or the relevant API endpoint definition) will need to determine the `language_code` from the incoming request or context.
    *   It will then instantiate and call the unified `AnalysisOrchestrator`, passing the `language_code`.
    *   It might be responsible for loading `translations_data` once and passing it, or letting the orchestrator handle its loading.
    *   It will need to be updated to call the unified `process_analytics` function instead of `process_analytics_viet` based on the determined language.

3.  **`pandai-assessment-analytics/app/analysis/orchestrator_viet.py`:**
    *   This file will be **deleted** after its logic is successfully merged into `orchestrator.py`.

## 6. Next Steps (Post-Approval)

1.  Modify `pandai-assessment-analytics/app/analysis/orchestrator.py` as described.
2.  Update `pandai-assessment-analytics/app/main.py` (or equivalent) to handle language detection and call the unified orchestrator.
3.  Delete `pandai-assessment-analytics/app/analysis/orchestrator_viet.py`.
4.  Thoroughly test report generation for both English and Vietnamese languages.

This plan focuses on a streamlined integration, ensuring that the new i18n-capable modules are used effectively while keeping the impact on the surrounding application structure to a minimum.