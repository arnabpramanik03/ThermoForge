
<p align="center">
  <img src="assets/logo.png" alt="ThermoForge Logo" width="140">
</p>

<h1 align="center">ThermoForge</h1>

<h3 align="center">Engineering Analysis Studio</h3>

<p align="center">
  <i>Integrating Engineering, Computation, and Innovation.</i>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-1.0.0--RC2-blue" alt="Version">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB" alt="Python">
  <img src="https://img.shields.io/badge/GUI-PySide6-41CD52" alt="GUI">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6" alt="Platform">
  <img src="https://img.shields.io/badge/Status-Release%20Candidate-orange" alt="Status">
  <img src="https://img.shields.io/badge/Mode-Offline-success" alt="Mode">
  <img src="https://img.shields.io/badge/License-Proprietary-lightgrey" alt="License">
</p>

---

## Overview

**ThermoForge Engineering Analysis Studio** is an integrated Windows desktop application designed for thermal engineering, numerical analysis, scientific visualization, CFD data post-processing, and engineering documentation.

ThermoForge combines analytical engineering calculations, material property management, numerical data analysis, and automated technical reporting within a unified offline workspace.

The application is designed for engineering students, academic researchers, and engineering professionals working with thermal systems, numerical simulations, and scientific data.

## Table of Contents

- [Key Features](#key-features)
- [Engineering Modules](#engineering-modules)
- [Material Database](#material-database)
- [CFD Data Analyzer](#cfd-data-analyzer)
- [Report Generator](#report-generator)
- [Technology Stack](#technology-stack)
- [Application Screenshots](#application-screenshots)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Development Roadmap](#development-roadmap)
- [Release Status](#release-status)
- [Development Team](#development-team)
- [Engineering Disclaimer](#engineering-disclaimer)
- [License](#license)

---

## Key Features

- Integrated thermal engineering analysis workspace
- Modern graphical interface with adaptive light and dark themes
- Analytical engineering calculations
- Interactive scientific graphs and numerical visualization
- Engineering material property management
- CFD data post-processing and comparative analysis
- Automated technical report generation
- PDF, Word, Excel, and CSV export capabilities
- Responsive layouts and collapsible navigation
- Local SQLite-based data storage
- Offline operation without external API dependencies

## Engineering Modules

| Module | Functionality |
| :--- | :--- |
| **Dashboard** | Centralized engineering workspace and module navigation |
| **Heat Transfer** | Conduction, convection, and radiation calculations |
| **Heat Sink Analysis** | Heat sink geometry and thermal performance calculations |
| **Dimensionless Numbers** | Calculation of engineering dimensionless parameters |
| **Material Database** | Material properties, scientific comparison, and custom records |
| **CFD Data Analyzer** | Numerical data analysis, validation, and scientific visualization |
| **Report Generator** | Automated engineering documentation and technical reporting |
| **About** | Application information and development team credits |

## Material Database

ThermoForge includes 150 reference material records covering different engineering material categories.

### Capabilities

- Material search and category filtering
- Single-click material details
- Improved material selection highlighting
- Thermal and physical property comparison
- Custom material creation, editing, and deletion
- SQLite-based local data management
- Scientific graph visualization
- Linear and logarithmic graph scales
- Excel and CSV export

Reference material properties are intended for preliminary engineering analysis and must be independently verified before practical design applications.

## CFD Data Analyzer

The CFD Data Analyzer provides an integrated environment for processing numerical simulation results and engineering datasets.

### Capabilities

- CSV, TXT, and Excel data import
- Statistical data analysis
- Residual convergence visualization
- Mesh independence and sensitivity studies
- Benchmark validation
- Multi-case comparison
- Thermal and flow calculations
- Graph customization
- Analysis session management
- High-resolution graph export

ThermoForge is a CFD post-processing and analytical application. It does not replace a dedicated CFD solver.

## Report Generator

The Report Generator supports structured engineering documentation and professional technical reporting.

### Capabilities

- Engineering report templates
- Automatic report population from supported analysis modules
- Editable report content
- Scientific equations and numerical tables
- Graph and image attachments
- Professional cover pages
- PDF document generation
- Editable Microsoft Word document export

## Technology Stack

| Technology | Purpose |
| :--- | :--- |
| Python | Core application development |
| PySide6 | Desktop graphical user interface |
| NumPy | Numerical computation |
| SciPy | Scientific computing |
| Pandas | Engineering data processing |
| Matplotlib | Scientific plotting and visualization |
| SQLite | Local material database |
| OpenPyXL | Excel document export |
| ReportLab | PDF document generation |
| Python-docx | Microsoft Word document generation |
| PyInstaller | Windows executable packaging |
| Inno Setup | Windows installer configuration |
| Git & GitHub | Version control and project collaboration |

---

## Application Screenshots

### 1. Engineering Dashboard

![Engineering Dashboard](assets/screenshots/dashboard.png)

### 2. Heat Transfer Analysis

![Heat Transfer Analysis](assets/screenshots/heat-transfer.png)

### 3. Heat Sink Analysis

**Geometry and Operating Parameters**

![Heat Sink Parameters](assets/screenshots/heat-sink-input.png)

**Thermal Performance and Temperature Distribution**

![Heat Sink Results](assets/screenshots/heat-sink-results.png)

### 4. Dimensionless Numbers

**Input Parameters**

![Dimensionless Numbers](assets/screenshots/dimensionless-input.png)

**Results and Flow Regime Visualization**

![Flow Regime Visualization](assets/screenshots/dimensionless-results.png)

### 5. Engineering Material Database

**Material Database Interface**

![Material Database](assets/screenshots/material-database.png)

**Material Properties**

![Material Properties](assets/screenshots/material-table.png)

**Thermal Conductivity Comparison**

![Thermal Conductivity Comparison](assets/screenshots/material-comparison.png)

### 6. CFD Data Analyzer

**CFD Analysis Workspace**

![CFD Data Analyzer](assets/screenshots/cfd-data-analyzer.png)

**Residual Convergence Analysis**

![Residual History](assets/screenshots/cfd-residuals.png)

**Mesh Independence Study**

![Mesh Independence](assets/screenshots/cfd-mesh.png)

**Benchmark Validation**

![Benchmark Validation](assets/screenshots/cfd-validation.png)

> CFD screenshots demonstrate application functionality using synthetic demonstration datasets. They should not be interpreted as independently validated research results.

### 7. About ThermoForge

![About ThermoForge](assets/screenshots/about.png)

---

## Project Structure

```text
ThermoForge/
│
├── assets/
│   ├── screenshots/
│   ├── logo.png
│   └── ThermoForge.ico
│
├── data/
│   ├── cfd_samples/
│   ├── materials.db
│   └── report_template.docx
│
├── src/
│   ├── cfd/
│   ├── materials/
│   ├── thermal/
│   ├── ui/
│   └── visualization/
│
├── main.py
├── requirements.txt
├── ThermoForge.spec
├── ThermoForge_Installer.iss
├── version_info.txt
├── README.md
├── CHANGELOG.md
├── LICENSE
└── .gitignore
```

| Directory | Description |
| :--- | :--- |
| `assets/` | Application branding and screenshots |
| `data/` | Material database, sample datasets, and report template |
| `src/cfd/` | CFD data processing and analytical backend |
| `src/materials/` | Material database management and export utilities |
| `src/thermal/` | Thermal engineering calculation modules |
| `src/ui/` | Application interface and report generation components |
| `src/visualization/` | Scientific visualization and graph export utilities |

## Installation

### Prerequisites

- Windows operating system
- Compatible Python 3 installation
- Git
- Internet connection for initial dependency installation

Visual Studio Code is recommended for development but is not required to execute the Python application.

### 1. Clone the Repository

Authorized collaborators can clone the repository using:

```powershell
git clone https://github.com/arnabpramanik03/ThermoForge.git
cd ThermoForge
```

Repository access and GitHub authentication may be required.

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

### 3. Install Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Launch ThermoForge

```powershell
.\.venv\Scripts\python.exe main.py
```

These commands use the virtual environment directly without requiring PowerShell activation.

> The source installation workflow is intended for authorized development and testing. Dependency compatibility and clean-environment installation are subject to ongoing release validation.

## Development Roadmap

### Implemented

- [x] Core engineering analysis modules
- [x] Heat transfer and heat sink calculations
- [x] Dimensionless number calculations
- [x] Engineering material database
- [x] Custom material management
- [x] CFD data post-processing
- [x] Scientific graph visualization and export
- [x] Automated engineering report generation
- [x] PDF and Word document export
- [x] Responsive application layouts
- [x] Adaptive light and dark themes
- [x] Initial Windows executable build
- [x] Windows installer configuration
- [x] Development team integration

### In Progress and Planned

- [ ] Clean-environment installation validation
- [ ] Expanded automated testing
- [ ] Material property source verification
- [ ] Standalone executable compatibility testing
- [ ] Windows security and signing resolution
- [ ] Third-party distribution licensing review
- [ ] Verified Windows installer distribution
- [ ] Microsoft Store distribution evaluation
- [ ] Stable v1.0.0 release
- [ ] Expanded engineering analysis capabilities

## Release Status

| Parameter | Status |
| :--- | :--- |
| Current Version | v1.0.0 RC2 |
| Development Stage | Release Candidate |
| Target Platform | Windows |
| Source Development | Active |
| Executable Packaging | Initial build completed |
| Windows Security Compatibility | Under investigation |
| Verified Public Distribution | Pending |
| Microsoft Store Availability | Not yet published |
| License | Proprietary |

ThermoForge is currently under active development.

Windows executable builds have been generated and submitted to Microsoft Security Intelligence for review. Python runtime operation has been tested successfully. Standalone executable compatibility with Windows Smart App Control remains under investigation.

A verified public standalone release is not yet available.

Release history and development updates are documented in the [CHANGELOG](CHANGELOG.md).

**Release page:** [ThermoForge v1.0.0 RC2](https://github.com/arnabpramanik03/ThermoForge/releases/tag/v1.0.0-rc2)

Repository access is currently restricted to authorized collaborators.

---

## Development Team

### Arnab Pramanik

**Founder & Lead Developer**

Mechanical Engineering  
Ghani Khan Choudhury Institute of Engineering and Technology (GKCIET), India

[![GitHub](https://img.shields.io/badge/GitHub-arnabpramanik03-181717?logo=github)](https://github.com/arnabpramanik03)

### Alipsa Basu

**Research & Development Contributor**  
**Project Collaborator**

Mechanical Engineering  
Ghani Khan Choudhury Institute of Engineering and Technology (GKCIET), India

[![GitHub](https://img.shields.io/badge/GitHub-alipsabasu25-181717?logo=github)](https://github.com/alipsabasu25)

### Project Collaboration

ThermoForge development is managed through GitHub-based version control and authorized project collaboration.

Contributors are encouraged to use dedicated development branches, documented changes, and pull requests for review before integration into the main development branch.

## Engineering Disclaimer

ThermoForge is intended for educational purposes, academic research, scientific data visualization, and preliminary engineering analysis.

Users must independently validate:

- Numerical calculations and analytical models
- Material properties and reference data
- Engineering assumptions
- Boundary conditions and input parameters
- Numerical simulation results

ThermoForge is not a certified engineering design tool or a replacement for professional engineering judgment.

The software should not be used as the sole basis for safety-critical or industrial engineering decisions.

## License

**Copyright © 2026 Arnab Pramanik. All Rights Reserved.**

ThermoForge Engineering Analysis Studio is proprietary software.

Unauthorized use, reproduction, modification, redistribution, or commercial exploitation is prohibited except as permitted by the applicable license, applicable law, or prior written permission from the copyright holder.

For complete licensing terms, refer to the [LICENSE](LICENSE) file.

Third-party libraries, dependencies, and externally sourced materials remain subject to their respective licenses and terms.

---

<p align="center">
  <b>ThermoForge Engineering Analysis Studio</b>
</p>

<p align="center">
  <i>Integrating Engineering, Computation, and Innovation.</i>
</p>

<p align="center">
  Copyright © 2026 Arnab Pramanik. All Rights Reserved.
</p>
