# Research Proposal (Draft) 

Title: Advancing socialiZe for Closed-Loop Zebrafish Social Behavior - Experiments: A Software Driven Research Plan 

### Abstract 

Understanding social behavior in zebrafish requires experimental systems that can deliver controlled stimuli, capture behavior with low latency, and support reproducible analysis. Existing workflows are often fragmented across custom - scripts and hardware specific pipelines, which limits replicability and increases engineering overhead. This project proposes the next development phase of socialiZe as a unified, web-based platform for zebrafish social behavior assays. - Building on the current repository state, the project will integrate modular real - time tracking, improve camera source portability, and strengthen the loop between stimulus generation and behavioral measurement. The software is already structured around a FastAPI backend and Svelte frontend, with implemented components for camera streaming, recording, asynchronous frame logging, file-based trajectory input, and stimulus preview/popout functionality. - However, key capabilities remain incomplete in the mainline, including robust real time fish tracking and generalized multi-camera support. The proposed work combines software engineering and behavioral neuroscience requirements: reliable temporal synchronization, biologically meaningful stimulus control, and practical usability for non-specialist users. The expected outcome is a - - reproducible, extensible platform suitable for open loop and closed loop social behavior experiments. 

## Introduction 

Zebrafish are a prominent vertebrate model for studying social behavior and its neural mechanisms. Their early-developing social preferences, tractable genetics, - and compatibility with high throughput experiments make them ideal for behavioral neuroscience and translational studies. A central practical challenge is experimental software: many laboratories rely on custom, locally optimized 

Research Proposal (Draft) 

1 

pipelines for stimulus presentation, camera acquisition, and analysis. These - systems work in house but are difficult to reproduce across sites. 

- socialiZe addresses this by providing a user facing environment for configuring visual stimuli and recording behavior. The current repository demonstrates meaningful progress toward this goal, including backend streaming/recording pathways and frontend controls for stimulus setup. The next research step is to - transform this foundation into a robust closed loop platform where behavior can be measured and, in future iterations, used to update stimulation in real time. 

## Literature Review 

Zebrafish social behavior emerges early in development and is strongly shaped by visual and motion cues LFacciol & Gerlai, 2020; Stednitz & Washbourne, 2020M. Shoaling and social preference paradigms demonstrate that zebrafish inherently - respond to biologically relevant movement patterns and social like form features, - supporting their robust use in controlled social affiliation experiments LSaverino & Gerlai, 2008; Nunes et al., 2020M. Recent behavioral investigations indicate that — biological motion is a particularly potent driver of affiliation even more so than — static conspecific forms reinforcing the critical importance of precise stimulus trajectory control in assay design LLarsch & Baier, 2018; Nunes et al., 2020M. 

- From a systems neuroscience perspective, zebrafish offer a valuable bridge - between quantifiable behavior and circuit level analysis, particularly for mapping - the social decision making network LSDMN) and forebrain orienting pathways - LTeles et al., 2015; Stednitz et al., 2018M. This systems level integration increases the demand for experimental software capable of synchronizing stimulus timing, acquisition metadata, and behavioral outputs with high fidelity (Štih et al., 2019M. 

- In parallel, a broad ecosystem of animal tracking tools exists, but practical - - constraints frequently remain regarding real time use, cross hardware portability, - and end user accessibility LRodriguez et al., 2018; Mathis & Mathis, 2020M. Advanced markerless tracking frameworks such as SLEAP, alongside dedicated - - - closed loop systems like Stytra, demonstrate that ultra low latency feedback pipelines are achievable when the architecture is designed around modular inference and efficient data streaming (Štih et al., 2019; Pereira et al., 2022M. For the current project phase, this literature supports a staged approach: begin with 

Research Proposal (Draft) 

2 

- - robust, heuristic based real time baseline tracking and clean interfaces - LRodriguez et al., 2018M, then enable higher complexity models or tracker switching without disrupting overarching experiment workflows. 

Overall, the literature motivates three software priorities: 

- ��> Accurate and configurable visual stimulus delivery. 

- ��> Reliable, timestamped behavioral tracking in real time. 

- 

- ��> Reproducible experimental pipelines that reduce dependence on ad hoc, lab specific code. 

## Current Repository Baseline and Gap Analysis 

The current repository provides a foundational architecture suitable for the proposed expansion, structured primarily around a FastAPI backend and a Svelte frontend. A preliminary review of the existing codebase indicates that several core components are functional, including the camera interface, stimulus display pathways, and video recording capabilities. Groundwork for temporal logging, - - utilizing asynchronous frame logging, and stimulus path ingestion via CSV style coordinate workflows are also present. 

Despite these advantages, critical gaps remain that prevent the system from functioning as a fully closed-loop platform. Most notably, real-time fish tracking - has not been consolidated into a dedicated, first class module separated from the main application logic. Furthermore, the existing camera feed architecture lacks - the portable abstraction necessary to prevent hardware lock in. Finally, the user - - — interface currently lacks a unified end to end workflow from tracking to — immediate stimulus update and requires comprehensive code cleanup, bug resolution, and documentation updates to ensure cross-site reproducibility. Addressing these gaps defines the scope of this project as a rigorous engineering and validation phase. 

## Research Objectives 

Research Proposal (Draft) 

3 

This project pursues four primary research and engineering objectives aimed at transitioning socialiZe into a robust, closed-loop experimentation platform: 

- Baseline Stabilization and Architecture Auditing: To systematically evaluate the existing codebase, document and resolve reproducible bugs, and ensure the stability of the frontend, backend, camera interface, and recording modules. 

- Implementation of a Modular Tracking System: To engineer a dedicated tracking module strictly segregated from the main application logic. This - 

- includes developing a basic real time tracking algorithm capable of generating timestamped CSV coordinate outputs, followed by the integration of enhanced, higher-complexity models utilizing a modular selection framework. 

- Integration of Real-Time UI Workflows and Controls: To seamlessly stream tracking coordinates to the frontend via toggleable live overlays, and to - 

- provide researchers with a real time tracking control panel for adjusting parameters such as sensitivity thresholds and fish size limits. 

- Enhancement of Stimulus Delivery and Platform Portability: To develop a fully detachable, resizable, and independent stimulus display window capable - 

- of cross monitor placement, alongside new features allowing researchers to upload and control custom conspecific video stimuli directly from the main user interface. 

## Methods 

### Software Development Strategy 

Development will proceed through an iterative, modular approach. Initial phases will focus on installing and testing the local application to catalog current functionalities and establish a stable codebase. Subsequent development will emphasize clear interface contracts between the backend tracking logic and frontend visualization. Code organization will be optimized by removing unused files, adding comprehensive comments to critical functions, and updating repository documentation to reflect all new functionalities. 

### Tracking Pipeline Implementation 

The tracking architecture will be designed for strict modularity, organizing code 

Research Proposal (Draft) 

4 

into reusable functions for frame acquisition, preprocessing, fish detection, coordinate extraction, and data saving. Phase 1 will implement a computationally - lightweight baseline tracker to ensure real time coordinate extraction and CSV - logging. Phase 2 will introduce algorithm switching capabilities, allowing the application to toggle seamlessly between the basic tracker and an enhanced tracking algorithm without disrupting the overarching application logic. 

### System Evaluation and UI Integration 

- Tracking output will be piped directly into the Svelte frontend, rendering a real time tracking overlay on the active video feed. To maximize experimental utility and replicate complex biological environments, a detachable stimulus window will be engineered, permitting independent movement and resizing across multiple monitors. System latency (acquisition-to-overlay delay) and tracking reliability (frame dropout) will be rigorously benchmarked under these conditions. 

### Biological Relevance Checks 

The finalized platform will undergo validation using standard zebrafish shoaling paradigms. This will evaluate whether the newly implemented custom conspecific - video features and real time parameter adjustments produce biologically coherent behavioral outputs in the test subjects. The primary goal at this stage is to guarantee software validity and temporal accuracy for behavioral studies, establishing a reliable foundation for future definitive biological discovery. 

## References 

Facciol, A., & Gerlai, R. L2020M. Zebrafish shoaling, its behavioral and neurobiological mechanisms, and its alteration by embryonic alcohol exposure: A review. Frontiers in Behavioral Neuroscience, 14, 572175. 

Larsch, J., & Baier, H. L2018M. Biological motion as an innate perceptual mechanism driving social affiliation. Current Biology, 28L15M, 2445]2451. 

Mathis, M. W., & Mathis, A. L2020M. Deep learning tools for the measurement of animal behavior in neuroscience. Current Opinion in Neurobiology, 60, 1]11. 

Nunes, A. R., et al. L2020M. Perceptual mechanisms of social affiliation in zebrafish. Scientific Reports, 10, 3642. 

Research Proposal (Draft) 

5 

- Pereira, T. D., et al. L2022M. SLEAPo A deep learning system for multi animal pose tracking. Nature Methods, 19L4M, 486]495. 

Rodriguez, A., Zhang, H., Klaminder, J., Brodin, T., Andersson, P. L., & Andersson, M. L2018M. ToxTrac: a fast and robust software for tracking organisms. Methods in Ecology and Evolution, 9L3M, 460]464. 

Saverino, C., & Gerlai, R. L2008M. The social zebrafish: behavioral responses to conspecific, heterospecific, and computer animated fish. Behavioural Brain Research, 191L1M, 77]87. 

Stednitz, S. J., et al. L2018M. Forebrain control of behaviorally driven social orienting in zebrafish. Current Biology, 28L15M, 2445]2451. 

Stednitz, S. J., & Washbourne, P. L2020M. Rapid progressive social development of zebrafish. Zebrafish, 17L1M, 11]17. 

- Štih, V., Petrucco, L., Kist, A. M., & Portugues, R. L2019M. Stytra: An open source, - integrated system for stimulation, tracking and closed loop behavioral experiments. PLOS Computational Biology, 15L4M, e1006699. 

Teles, M. C., Almeida, O., Lopes, J. S., & Oliveira, R. F. L2015M. Social interactions - elicit rapid shifts in functional connectivity in the social decision making network of zebrafish. Proceedings of the Royal Society B, 282L1816M, 20151099. 

Research Proposal (Draft) 

6 

