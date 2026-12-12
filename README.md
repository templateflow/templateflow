## *TemplateFlow Archive*

[![RRID:SCR_021876](https://img.shields.io/badge/RRID-SCR__021876-blue)](https://scicrunch.org/resources/Any/record/nlx_144509-1/SCR_021876/resolver?q=templateflow&l=templateflow)
[![Update Archive](https://github.com/templateflow/templateflow/actions/workflows/build-skeleton.yml/badge.svg)](https://github.com/templateflow/templateflow/actions/workflows/build-skeleton.yml)

This repository corresponds to the [DataLad](https://datalad.org) super-dataset of the *TemplateFlow* infrastructure.
Therefore, this repository indexes actual template datasets (Git repositories), that are linked as Git submodules.
This repository is the right place to send issues affecting the whole infrastructure. It is automatically managed via GitHub Actions.

### About
Reference anatomies of the brain and corresponding atlases play a central role in experimental neuroimaging workflows and are the foundation for reporting standardized results.
The choice of such references —i.e., *templates*— and atlases is one relevant source of methodological variability across studies, which has recently been brought to attention as an important challenge to reproducibility in neuroscience.
*TemplateFlow* is a publicly available framework for human and nonhuman brain models.
The framework combines an open database with software for access, management, and vetting, allowing scientists to distribute their resources under FAIR —findable, accessible, interoperable, reusable— principles.
*TemplateFlow* supports a multifaceted insight into brains across species, and enables multiverse analyses testing whether results generalize across standard references, scales, and in the long term, species, thereby contributing to increasing the reliability of neuroimaging results.

Please visit www.templateflow.org for a more comprehensive description of this project. News and some discussions take place at [the Nipy discourse platform](https://nipy.discourse.group/c/nipreps/9).

### Shared documents
`docs/atlases/<label>.md` describes each atlas that two or more templates hold.
Each template's own page on such an atlas covers its files and license, and points here with a TemplateFlow URI, `tf::docs/atlases/<label>.md` (a path from the Archive's root, as BIDS URIs name files of a dataset).

`docs/licenses/` holds the texts of the SPDX-listed licenses that templates apply to some of their files and whose text names no copyright holder (CC0-1.0, CC-BY-4.0, CC-BY-SA-4.0).
A template's LICENSE, and any other license text, stay in the template.

### Vision
The rationale behind *TemplateFlow* and how we envision it as a fundamental instrument to neuroimaging studies is presented in our preprint:

> Ciric R. et al., 2021. doi:[10.1101/2021.02.10.430678](https://doi.org/10.1101/2021.02.10.430678)

### Acknowledgments

This work is steered and maintained by the [NiPreps Community](https://www.nipreps.org).
The development of this framework is supported by the NIMH (RF1MH121867, RAP, OE).

Thanks to the [DataLad](https://datalad.org) developers, as we rely on their wonderful tool for the management of the *TemplateFlow Archive*.
