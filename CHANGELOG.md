# Changelog

All notable changes to ThermoForge Engineering Analysis Studio will be documented in this file.

## [1.0.0-rc2] - 2026-12-22 - Build 4713fcc

### Added

- Integrated scientific report generation engine.
- Automatic collection of completed engineering analyses.
- Combined technical reports across supported modules.
- Result-dependent scientific summaries and conclusions.
- Numbered equations, tables, figures, and captions.
- Material property provenance and reference information.
- Author, department, and institution fields.
- Export destination validation and retry support.
- Persistent last successful export directory.
- Atomic document saving and manual draft protection.

### Improved

- On-demand module initialization and lazy loading.
- Median startup time reduced from 3017.2 ms to 361.6 ms.
- Approximately 88.02% startup time reduction in controlled source tests.
- Publication-quality graphs with white report backgrounds.
- Scientific numerical formatting and report organization.
- PDF and Word document export reliability.
- Responsive interface layouts and calculation controls.
- Windows application branding and taskbar icon.
- Development team recognition and contributor credits.

### Fixed

- Automatic report capture failures during graph generation.
- Report graph rendering and formatting issues.
- Document export failures with unavailable destinations.
- Unnecessary blank pages in tested scientific reports.
- Application startup overhead from eager module loading.

### Build and Verification

- Standalone Windows x64 executable generated using PyInstaller 6.22.3.
- Backend regression testing completed.
- Windows GUI integration testing completed.
- Local standalone executable launch verified.
- Portable ZIP integrity verified.
- Extracted portable application launch verified.
- Successful local execution with Smart App Control enabled.
- Microsoft Security Intelligence review completed on December 22, 2026.
- Final determination: Not malware.
- Incorrect Smart App Control blocking officially remediated.
- Microsoft-reviewed executable backup created and SHA256 verified.
- Source changes synchronized with the private GitHub repository.

### Known Limitations

- Startup benchmarks represent controlled offscreen Python source tests, not packaged executable benchmarks.
- Independent clean-machine compatibility testing remains pending.
- Microsoft remediation applies to the submitted executable and does not constitute code signing, Store certification, or approval of future builds.
- Third-party distribution licensing clarification remains pending.
- Material reference properties require independent verification.

### Release Status

Updated Release Candidate 2 for authorized private evaluation and testing. Public standalone distribution and Microsoft Store publication remain pending.

---


## [1.0.0-rc2] — 2026-12-16

### Added

- Integrated engineering dashboard with six functional analysis modules.
- Analytical heat transfer calculations for conduction, convection, and radiation.
- Rectangular plate-fin heat sink performance analysis.
- Fin efficiency, effectiveness, thermal resistance, and temperature distribution calculations.
- Dimensionless number calculations with graphical interpretation.
- Engineering material database containing 150 material records.
- Advanced material property comparison and visualization.
- Custom material creation, modification, and deletion.
- Material data export in Excel and CSV formats.
- High-resolution graph export in multiple file formats.
- CFD data post-processing and statistical analysis.
- Residual convergence visualization.
- Mesh independence analysis.
- Benchmark validation and comparative data visualization.
- CFD analysis session management.
- Engineering report generation in PDF and editable Word formats.

### Improved

- Professional dark-themed engineering interface.
- Responsive navigation and collapsible sidebar.
- Input validation and calculation feedback.
- Material property documentation and source references.
- Graph formatting and visualization controls.
- Application branding and developer information.
- Interface layout and button readability.

### Known Limitations

- ThermoForge is an analytical engineering and CFD post-processing application, not a standalone CFD solver.
- Material properties are representative reference values and require independent verification.
- Engineering results depend on the validity of input parameters and applicable analytical models.
- Further numerical validation and compatibility testing are required before stable release.

### Release Status

Release Candidate 2 — Intended for evaluation and demonstration, subject to the applicable proprietary software license.

---

**Founder & Lead Developer:** Arnab Pramanik

**Research & Development Contributor:** Alipsa Basu

Copyright © 2026 Arnab Pramanik. All Rights Reserved.