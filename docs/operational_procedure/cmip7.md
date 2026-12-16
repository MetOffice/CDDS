# Generating CMORised data with CDDS for CMIP7 simulations using the CDDS Workflow

!!! tip
    Use `<script> -h` or `<script> --help` to print information about the script, including available parameters.

## Outline of CDDS processing

The following diagram gives a rough outline of the path for processing for CMIP7. 
Clicking on boxes will either take you directly to the appropriate form (UKCNSP github membership required) or to the
appropriate section of this document.

<div align="center">
```mermaid
flowchart TD
    A["(1) Register Simulation"] --> B["(2) Generate Request"]
    B --> C["(3) Create operational simulation issue (private)"]
    C --> D["(4) Modify Request file"]
    D --> E["(5-7) Run CDDS and monitor workflows"]
    E --> F["(8) Prepare operational simulation issue for review"]
    F --> G["(9) Tidy up"]

    click A "https://github.com/UKNCSP/CDDS-simulation-metadata/issues/new?template=add_workflow_metadata.yml" "Simulation registration form"
    click B "https://github.com/UKNCSP/CDDS-simulation-metadata/issues/new?template=generate_request_file.yml" "Request generation form"
    click C "https://github.com/UKNCSP/CDDS-CMIP7-processing/issues/new?template=ticket.yml" "Operational simulation issue form"
    click D "#4-modify-request-file"
    click E "#5-prerequisites-for-running"
    click F "#8-prepare-cdds-operational-simulation-issue-for-review-submission"
    click G "#9-run-cdds-teardown"

    style A fill:#FFADAD,stroke:#D77A7A,stroke-width:2px,color:#000000
    style B fill:#FFD6A5,stroke:#D6A26D,stroke-width:2px,color:#000000
    style C fill:#FDFFB6,stroke:#D6D777,stroke-width:2px,color:#000000
    style D fill:#CAFFBF,stroke:#9FD18F,stroke-width:2px,color:#000000
    style E fill:#A0C4FF,stroke:#6F96D6,stroke-width:2px,color:#000000
    style F fill:#BDB2FF,stroke:#8F84D6,stroke-width:2px,color:#000000
    style G fill:#FFC6FF,stroke:#D69FD6,stroke-width:2px,color:#000000
```
</div>
Please ensure that you have read the following documentation before starting your first set of CDDS processing or if you are unsure of the steps to take.

## 1. Simulation registration

Before processing data for CMIP7 your simulation metadata must be registered via the [CDDS-simulation-metadata](https://github.com/UKNCSP/CDDS-simulation-metadata)
repository. Please create an issue via the [Add/Modify Workflow Metadata](https://github.com/UKNCSP/CDDS-simulation-metadata/issues/new?template=add_workflow_metadata.yml) form. Please be mindful that this is a public repository.

Once **successful**  a workflow metadata file will be created in the [workflow_metadata](https://github.com/UKNCSP/CDDS-simulation-metadata/tree/main/workflow_metadata)
named according to the workflow id, and the table of runs [here](https://ukncsp.github.io/CDDS-simulation-metadata/) will be updated. 
A list of variables requested in the [CMIP7 Data Request](https://wcrp-cmip.org/cmip-phases/cmip7/cmip7-data-request/) will be produced and 
added to the [variables](https://github.com/UKNCSP/CDDS-simulation-metadata/tree/main/variables) directory organised by Data Request version (e.g. v1.2.2.5). 
All variable list files are named in the format of `<model_workflow_id>_<experiment>_<model>.txt` (e.g. if you are running u-dv341 using the experiment piControl and the model UKCM2-0-LL, the variable list file will be named `u-dv341_piControl_UKCM2-0-LL.txt`).
Please use the most recent Data Request version for processing unless you have a *very* good reason that you have discussed with the CDDS team.

Attempts to register workflow metadata that do not match the definition in the [CMIP7 CVs](https://esgvoc.ipsl.fr/?projects=cmip7) will fail. If an experiment has not yet been registered or the parent information is inconsistent with the definition within CMIP7 the github actions will fail and a comment will be added to the issue to this effect.

!!! important
    If the workflow metadata file contains incorrect information, this will be propagated through CDDS. As such, it is 
    critically important that the information in these files is correct. Once data has been published it takes a 
    non-trivial amount of effort to correct the problem, so please check that the data provided here is correct.

## 2. Request file generation

The request file is the core control file used to control CDDS and simulations need to be registered in order to generate one.  
The form [here](https://github.com/UKNCSP/CDDS-simulation-metadata/issues/new?template=generate_request_file.yml) can be used to generate a request; 
enter the workflow id, select the platform (Met Office or JASMIN), select the streams to be processed (see sub section below) and add a package name that is 
unique for the simulation being processed.

Note that certain fields within the request need to be manually updated and paths updated prior to use.

!!! important
    Do not attempt to edit the request file directly on the [CDDS-simulation-metadata](https://github.com/UKNCSP/CDDS-simulation-metadata) repository. Changes should only be made to your locally downloaded copy. Any changes should be documented in the *CDDS operational simulation issue* (created in the next step).


### Streams

Typical streams used for CDDS;

| stream id | format | frequency | notes |
| --- | --- | --- | ---| 
| `afx` | PP | fx | Fixed fields such as masks and orography| 
| `ap4` | PP | monthly | |
| `ap5` | PP | monthly | |
| `apu` | PP | monthly | Unpacked data |
| `ap6` | PP | daily | |
| `ap7` | PP | 6 hourly | |
| `ap8` | PP | 3 hourly | |
| `ap9` | PP | hourly | |
| `apt` | PP | timestep | usually only used for site specific data |
| `ofx` | netCDF | fx | Fixed fields such as masks| 
| `onm` | netCDF | monthly | ocean |
| `ond` | netCDF | daily | ocean |
| `inm` | netCDF | monthly | sea-ice |
| `ind` | netCDF | daily | sea-ice |

Other streams *may* be usable, but please contact the CDDS team for advice.

### Packages

CDDS is designed to handle a "package" of simulation data at one time; a set of variables from a particular simulation 
run. Multiple "packages" can be run for a given simulation to add new or corrected variables to the archive. Each package 
should be run using a separate processing (`proc`) and `data` directory. The simplest way to separate two run throughs 
of CDDS is to use a different package name. This is set through the `package` entry in the `[common]` section of the
request file.

We recommend using either sequential names (*round-1*, *round-2*, etc) or a datestamp (*round-2026-08-01*) for the `package` field.

!!! important
    Please ensure that package names are unique for a particular run through of CDDS. Failing to do this can lead to multiple problems and confusion when debugging problems.

### Partial processing of a simulation

In certain circumstances it may be desirable to process and submit a subset of an entire simulation, i.e. the first 250 
years of the `esm-piControl` simulation. Please contact the [CDDS Team](mailto:cdds@metoffice.gov.uk) to discuss this 
prior to starting processing to:

1. Get appropriate guidance on the steps needed to correctly construct the request and variables file.
2. Arrange for an appropriate [Errata](https://errata.esgf.io) to be issued following submission of data sets.

### UKESM1-3 variables with conflicting mappings

A small number of variables have conflicting mappings between different frequencies under UKESM1-3-LL. CDDS currently has no nice way of handling this under the main UKESM1-3 mapping plugin. To allow these variables to still be produced, a new mapping plugin (`ukesm1p3x`) has been created. This has the same functionality as the standard `ukesm1p3` mapping, however it contains the required expressions to produce the **daily** frequency of the variables with conflicting mappings.
- sbl_tavg-u-hxy-u@day
- chl_tavg-ols-hxy-sea@day
- o2_tavg-ols-hxy-sea@day
- phyc_tavg-ols-hxy-sea@day

!!! important
    This mapping plugin should only be used when attempting to produce the variables listed. Please contact a member of the CDDS team for support in doing this.

## 3. Creating an operational simulation issue

The *CDDS operational simulation issue*, see the [list of CDDS operational simulation issues](https://github.com/UKNCSP/CDDS-CMIP7-processing/issues), is the 
primary route for documenting progress of processing and for requesting support with processing.

Once you have a request file (see above) and are ready to start processing please fill out the 
[form to create a new operational issue](https://github.com/UKNCSP/CDDS-CMIP7-processing/issues/new?template=ticket.yml), 
reporting the workflow ID, package and either linking to the request file and variables list or indicating that you would will attach the files directly to the issue.

When you are ready to start work on this issue please add the `in progress` label.

## 4. Modify Request file

We recommend a separate working directory for each CDDS package for clarity and run CDDS from this location. 
It would be helpful to document this in your *CDDS operational simulation issue*.
Download the request config file and variables list and make any modifications updating your *CDDS operational simulation issue* accordingly.

!!! important
    The `request.cfg` file contains all information that is needed to process the data through CDDS. The process of creating a request file on github does 
    not set all values, it must be adjusted manually.

You will need to adjust your `request.cfg`:

1. Open the `request.cfg` via a text editor, e.g. `vim` or `gedit`.

2. The following values need to be set manually:

=== "MOHC"

    | Section | Key | Description |
    |:---|:---|:---|
    | <span style="white-space: nowrap">`[data]`</span> | <span style="white-space: nowrap">`variable_list_file`</span> | Full path to your variable list file |
    | <span style="white-space: nowrap">`[common]`</span> | <span style="white-space: nowrap">`root_proc_dir`</span> | Path to your processing directory (e.g. `$SCRATCH/cdds_proc`) |
    | <span style="white-space: nowrap">`[common]`</span> | <span style="white-space: nowrap">`root_data_dir`</span> | Path to your data directory (e.g. `$SCRATCH/cdds_data`) |

=== "JASMIN"

    | Section | Key | Description |
    |:---|:---|:---|
    | <span style="white-space: nowrap">`[data]`</span> | <span style="white-space: nowrap">`variable_list_file`</span> | Full path to your variable list file |
    | <span style="white-space: nowrap">`[common]`</span> | <span style="white-space: nowrap">`root_proc_dir`</span> | Path to your processing directory on your Group Workspace |
    | <span style="white-space: nowrap">`[common]`</span> | <span style="white-space: nowrap">`root_data_dir`</span> | Path to your data directory on your Group Workspace |
    | <span style="white-space: nowrap">`[conversion]`</span> | <span style="white-space: nowrap">`skip_extract`</span> | Defaults to `True` on JASMIN to process local data from disk. Set to `False` only if extracting from MASS |
    | <span style="white-space: nowrap">`[conversion]`</span> | <span style="white-space: nowrap">`skip_archive`</span> | Set to `True` to skip MASS archive tasks |
    | <span style="white-space: nowrap">`[conversion]`</span> | <span style="white-space: nowrap">`jasmin_account`</span> | **(Optional)** Appropriate account name used for SLURM job submission on LOTUS (see [JASMIN documentation](https://help.jasmin.ac.uk/docs/batch-computing/how-to-submit-a-job/#new-slurm-job-accounting-hierarchy)). Can be left blank if you have a default SLURM account configured. |

!!! note
    Please check the other values as well and make adjustments as needed. Ensure any adjustments are recorded on the *CDDS operational simulation issue*. For any help, please contact the [CDDS Team](mailto:cdds@metoffice.gov.uk) or tag `@UKNCSP/cdds` on your issue.

!!! info
    The MIP era (`CMIP7`) you are using is defined in the value `mip_era` of the `metadata` section.

### Changes when working with local data

If you are working with data on disk, e.g. retrieved manually, through MOOMIN at the Met Office, or stored locally on a Group Workspace on JASMIN, ensure `skip_extract` is set to True in the request file:

| Section | Key | Description |
|:---|:---|:---|
| `[conversion]` | `skip_extract` | Set to `True` to skip extract tasks from MASS |

To link your local data to the CDDS data input directory, activate the CDDS installation (see [below](#6-activate-the-cdds-install)) and run:

```bash
cdds_arrange_input_data <request file> <directory to search for data>
```

This will search the directory you specify for model output to be used and create **symbolic links** to each file.

!!! important
    It is critially important that the data provided on disk covers the complete time range specified in the request file.
    Please ensure that in particular all data for the last and first years is present before proceeding with processing. 
    Recovering from a missing month at the start or end of the process may be difficult so please ensure that any issues
    identified by the validation tasks are dealt with. Failing to do this may be difficult to recover from.



## 5. Prerequisites for running

Before proceeding with the CDDS Operational Procedure, please ensure that:

=== "MOHC"

    - [x] You use a bash shell. CDDS uses Conda which can experience problems running in a shell other than bash.

        !!! tip 
            You can check which shell you use by following command:
            ```
            echo $SHELL
            ```
            If the result is not `/bin/bash`, you can switch to a bash shell by running:
            ```
            /bin/bash
            ```

    - [x] You belong to the `cdds-data` group.

        !!! tip 
            Type `groups` on the command line to print the groups you're in.

    - [x] You have write permissions to `moose:/adhoc/projects/cdds/` on MASS.

        If your user id does not have `readwrite-delete` permissions please contact the CDDS team so that you can be given the required permissions to archive data.

        !!! tip
            You can check if you have correct permissions by running following command and check if your moose username is included 
            in the access control list output:
            ```
            moo getacl moose:/adhoc/projects/cdds
            ```

        !!! note
            If you are planning to extend a dataset temporally rather than to add variables missed from a previous round, please contact the [CDDS Team](mailto:cdds@metoffice.gov.uk), as we will need to elevate your permissions to `readwrite`.

=== "JASMIN"

    - [x] You use a bash shell. CDDS uses Conda which can experience problems running in a shell other than bash.

        !!! tip 
            You can check which shell you use by following command:
            ```
            echo $SHELL
            ```
            If the result is not `/bin/bash`, you can switch to a bash shell by running:
            ```
            /bin/bash
            ```

    - [x] You are logged in to `cylc2.jasmin.ac.uk`:
        ```
        ssh <username>@cylc2.jasmin.ac.uk -XYA
        ```
        Workflows must be launched and monitored from this host.

    - [x] You have the Metomi path added to your `~/.bashrc`:
        ```bash
        export PATH=/apps/jasmin/metomi/bin:$PATH
        ```
        Without this, Cylc tasks will fail with errors such as `cylc: command not found` or `metomi` not found.

    - [x] Your home and `cylc-run` directories grant read and execute access so CDDS support can inspect Cylc Review to diagnose workflow failures:
        ```bash
        chmod a+rx ~
        chmod -R a+rx ~/cylc-run
        ```

If any of the above are not true please contact the [CDDS Team](mailto:cdds@metoffice.gov.uk) for guidance.

## 6. Activate the CDDS install

1. Setup the environment to use the central installation of CDDS and its dependencies:
   ```
   source ~cdds/bin/setup_env_for_cdds <cdds_version>
   ```
   where `<cdds_version>` is the version of CDDS you wish to use, e.g. `4.0.0`. Unless instructed otherwise 
   you should use the most recent version of CDDS available (to ensure that all bugfixes are picked up), and 
   this version should be used in all stages of the package being processed. If in doubt contact the CDDS team 
   for advice.

2. **Issue**: Record the version of CDDS being used on the *CDDS operational simulation issue*.

!!! note
    * The available version numbers for this script can be found [here](https://github.com/MetOffice/CDDS/tags).
    * If you wish to deactivate the CDDS environment then you can use the command `conda deactivate`.


## 7. Run the CDDS workflow 

If running a single request configuration, please follow the standard process as described in the [Quickstart tutorial](https://metoffice.github.io/CDDS/latest/tutorials/quickstart/). Assuming you have your request file and variable list set up, this simply involves running the following commands:

=== "MOHC"

    1. Activate the environment:
       ```bash
       source ~cdds/bin/setup_env_for_cdds <cdds_version>
       ```
    2. Create the directory structure:
       ```bash
       create_cdds_directory_structure <path to your request.cfg>
       ```

    3. If working with local data (e.g. retrieved via MOOMIN), run `cdds_arrange_input_data`
        before proceeding:
       ```bash
       cdds_arrange_input_data <path to your request.cfg> <directory to search for data>
       ```
        This searches the specified directory for model output files and creates symbolic links in the CDDS input directory. Skip this step if extracting data from MASS.

    4. Create the internal variable lists used by CDDS:
       ```bash
       prepare_generate_variable_list <path to your request.cfg>
       ```
    5. Launch the cylc conversion workflow:
       ```bash
       cdds_convert <path to your request.cfg>
       ```

=== "JASMIN"

    1. Activate the environment:
       ```bash
       source ~cdds/bin/setup_env_for_cdds <cdds_version>
       ```
    2. Create the directory structure:
       ```bash
       create_cdds_directory_structure <path to your request.cfg>
       ```

    3. **If working with local data (rather than retrieving input data from MASS), run `cdds_arrange_input_data`
        before proceeding:
       ```bash
       cdds_arrange_input_data <path to your request.cfg> <directory to search for data>
       ```
       If working with data already on disk (the default workflow on JASMIN), this searches the specified directory for model output files and creates symbolic links in the CDDS input directory. Skip this step if extracting data from MASS.

    4. Create the internal variable lists used by CDDS:
       ```bash
       prepare_generate_variable_list <path to your request.cfg>
       ```
    5. Launch the cylc conversion workflow:
       ```bash
       cdds_convert <path to your request.cfg>
       ```

This process can be monitored via the cylc gui or cylc review. If a workflow has issues, due to task failure, it will stall, and you will receive an e-mail.Further guidence on this process can be found in the [Quickstart tutorial](https://metoffice.github.io/CDDS/latest/tutorials/quickstart/).

### Running a batch of requests with the processing workflow

For a large batch of requests, the processing workflow runs the steps above for each request in turn. It does 
not run `cdds_arrange_input_data`, so input data is extracted from MASS.

1. Activate the environment:
   ```bash
   source ~cdds/bin/setup_env_for_cdds <cdds_version>
   ```
2. Check out the processing workflow, where `<path to request configuration>` is either a single request file or a 
   directory containing files matching `*request*.cfg`:
   ```bash
   checkout_processing_workflow <name for processing workflow> \
   <path to request configuration> \
   --workflow_destination .
   ```
!!! info
    A directory containing a rose workflow will be placed in a subdirectory under the location specified in 
    `--workflow_destination`. If this is not specifie `~/roses/`.

3. Run the workflow with Cylc 8:
   ```bash
   export CYLC_VERSION=8
   cd <name for processing workflow>
   cylc vip .
   ```

#### Monitor the processing workflow

Packages are processed one at a time. A single `poller` task checks every 5 minutes whether each conversion 
workflow has completed; when one has, `cdds_complete_<workflow name>` runs and the next package starts.

!!! note
    Failed (red) `poller` jobs are expected: each job exits with an error while any conversion workflow is unfinished, 
    so that Cylc retries it.

### Monitor conversion workflow

A single cylc workflow will be launched by the `cdds_convert` command which requires monitoring by the user to handle any issues encountered. 
This can be done using cylchub, the cylc tui command or the cylc review service.

Conversion workflows will usually be named `cdds_<workflow_base_name>`. Each stream is processed by its own set of 
tasks within that workflow, named with a `_<stream>` suffix.
If a workflow has issues, due to task failure, it will stall, and you will receive an e-mail.

If you hit issues or are unsure how to proceed update the *CDDS operational simulation issue* for your package with 
anything you believe is relevant (include the location of your working directory) add the label `help needed` and tag `@UKNCSP/cdds` or 
email the [CDDS Team](mailto:cdds@metoffice.gov.uk) for advice.

In the steps below, `$CDDS_PROC_DIR` and `$CDDS_DATA_DIR` refer to the proc and data directories for your package:
```
<root_proc_dir>/<mip_era>/<mip>/<model_id>_<experiment_id>_<variant_label>/<package>/
<root_data_dir>/<mip_era>/<mip>/<model_id>_<experiment_id>_<variant_label>/<package>/
```
where `root_proc_dir` and `root_data_dir` are the values specified in the request configuration.

The conversion workflows run the following steps:

- [x] `run_extract_<stream>`

    ??? info "Extract"
        * Run CDDS Extract for this stream. 
        * Runs in `long` queue with a wall time of 2 days.
        * If there are any issues with extracting data they will be reported in the `job.out` log file in the workflow and the 
          `$CDDS_PROC_DIR/extract/log/cdds_extract_<stream>_<date stamp>.log` log file and the task will fail.
        * The extraction task will automatically resubmit 4 times if it fails and manual intervention is required to proceed.
        * Most issues are related to either MASS (i.e. moo commands failing), file system anomalies (failure to create files /directories) or running out of time.
        * Identify issues either by searching for "CRITICAL" in the `job.out` logs in Cylc Review or by using 
          ``` 
          grep CRITICAL $CDDS_PROC_DIR/extract/log/cdds_extract_<stream>_<date stamp>.log
          ```
        * If the issue appears to be due to MASS issues you can re-run the failed CDDS Extract job by re-triggering the 
          `run_extract_<stream>` task via the cylc gui or via the cylc command line tools:
          ```
          cylc trigger 'cdds_<workflow_base_name>//*/run_extract_<stream>:failed'
          ```
        * If in doubt update your *CDDS operational simulation issue* and contact [CDDS Team](mailto:cdds@metoffice.gov.uk) for advice.

- [x] `validate_extract_<stream>`

    ??? info "Extract Validation"
        Validation of the output is now performed as a separate task from extracting it. This task will report missing 
        or unexpected files and unreadable netCDF files.

- [x] `setup_output_dir_<stream>`

    ??? info "Setup Output Directory"
        This task will create output directories for conversion output.

- [x] `initialiser_<stream>`

    ??? info "MIP Convert initialiser"
        Used to manage flow of tasks.

- [x] `mip_convert_<stream>_<grid group>`

    ??? info "MIP Convert"
        * Run MIP Convert to produce output files for a small time window for this simulation.
        * Will retry up to 3 times before workflow stalls.
        * CRITICAL issues are appended to `$CDDS_PROC_DIR/convert/log/critical_issues.log`. 
          These will likely need user action to correct for. So, update your *CDDS operational simulation issue* and 
          contact [CDDS Team](mailto:cdds@metoffice.gov.uk) for advice.
        * The CRITICAL log file will not exist if there are no critical issues.
        * A variant named `mip_convert_first_<stream>_<grid group>` may be launched to align the cycling dates with 
          the concatenation processing.

- [x] `finaliser_<stream>`

    ??? info "MIP Convert Finaliser"
        This ensures that Concatenation Tasks are launched once all MIP Convert tasks have been successfully performed 
        for a particular time range. It also updates time, memory and disk usage requirements for the processing to 
        optimise use of SLURM queues.

- [x] `organise_files_<stream>`

    ??? info "Organise Files"
        * Re-arranges the output files on disk from a directory structure created by the MIP Convert tasks of the form 
        ```
        $CDDS_DATA_DIR/output/<stream>_mip_convert/<YYYY-MM-DD>/<grid>/<files>
        ```
        to 
        ```
        $CDDS_DATA_DIR/output/<stream>_concat/<MIP table>/<variable name>/<files>
        ```
        * Ready for concatenation. A variation named `organise_files_final_<stream>` does the same thing but at the end 
          of the conversion process.
 
- [x] `mip_concatenate_setup_<stream>`

    ??? info "MIP Concatenate Setup"
        * This step constructs a list of concatenation jobs that must be performed

- [x] `mip_concatenate_batch_<stream>`

    ??? info "MIP Concatenate Batch"
        * Perform the concatenation commands (`ncrcat`) required to join small files together. 
        * Runs in `long` queue with a wall time of 2 days and can retry up to 3 times before workflow stalls 
          (failures are usually due to running out of time while performing a concatenation).
        * Only one `mip_concatenate_batch_<stream>` task can run at one time.
        * Issues can be identified using:
          ```
          grep CRITICAL $CDDS_PROC_DIR/convert/log/mip_concatenate_*.log
          ```
          If any critical issues arise or tasks fail update your *CDDS operational simulation issue* and 
          tag `@UKNCSP/cdds` or contact the [CDDS Team](mailto:cdds@metoffice.gov.uk) for advice.
        * Output data is written to 
          ```
          $CDDS_DATA_DIR/output/<stream>/<MIP table>/<variable name>/<files>
          ```

- [x] `run_repack_<stream>`

    ??? info "Repacking"
        Runs the [CMIP7 repacking tools](https://github.com/NCAS-CMS/cmip7_repack) on all output to optimise the data files for reading.

- [x] `run_qc_<stream>`

    ??? info "Quality Check (QC)"
        * Run the QC process on output data for this stream
        * Produces a report at:
          ```
          $CDDS_PROC_DIR/qualitycheck/report_<stream>_<datestamp>.json
          ```
          and a list of variables which pass the quality checks at:
          ```
          $CDDS_PROC_DIR/qualitycheck/approved_variables_<stream>_<datestamp>.txt
          ```
          and a log file at:
          ```
          $CDDS_PROC_DIR/qualitycheck/log/qc_run_and_report_<stream>_<datestamp>.log
          ```
        * The approved variables file will have one line per successfully produced Dataset of the form: 
          ```
          <MIP table>/<variable name>;<Directory containing files>
          ```
        * This task will fail if any QC issues are found and will not resubmit. If this occurs please update your *CDDS operational simulation issue* 
          and contact the [CDDS Team](mailto:cdds@metoffice.gov.uk) for advice. 
 
- [x] `run_transfer_<stream>`

    ??? info "Transfer"
        * Archive data for variables that are marked active in the requested variables file produced by CDDS Prepare and 
          have successfully passed the QC checks, i.e. are listed in the approved variables file.
        * Will not automatically retry, even if failure was due to MASS/MOOSE issues.
        * The location in MASS to which these data are archived is determined by the `output_mass_suffix` argument 
          specified in the request configuration file.
        * Task will fail if
          * There are MASS issues: For example if the following command returns anything there has been a MASS outage and you can re-trigger the task:
            ```
            grep SSC_STORAGE_SYSTEM_UNAVAILABLE $CDDS_PROC_DIR/archive/log/cdds_store_<stream>_<date stamp>.log
            ```
          * An attempt is made to archive data that already exists in MASS. If this occurs please update your *CDDS operational simulation issue* 
            and tag `@UKNCSP/cdds` add the `help needed` label to your issue  or contact the [CDDS Team](mailto:cdds@metoffice.gov.uk) for advice.

    !!! important "VERY IMPORTANT"
        **Do not attempt to delete data from MASS without consultation with [CDDS support](mailto:cdds@metoffice.gov.uk).**

- [x] `run_sim_review`

    ??? info "Simulation review"
        To ease the submission process our automated review script is run as the last task in the workflow. We will use this to determine whether
        data is fit for publication.

- [x] `workflow_complete`

    ??? info "Completion"
        This is a dummy task that is the last thing to run in the workflow -- this is to support inter workflow dependencies 

If all goes well the workflow will complete. Please be sure to periodically check on your workflows progress and confirm that it has completed before updating your *CDDS operational simulation issue*.

### What to do when things go wrong

On occasion issues will arise with tasks performed by users of CDDS and these will trigger `CRITICAL` error messages in 
the logs and usually require user intervention. Many simple issues (MASS/MOOSE or file system problems) can be resolved 
by re-triggering tasks. When you take any action please ensure that you update your *CDDS operational simulation issue* 
and if support is needed add the `help needed` label and mention `@UKNCSP/cdds` to alert the CDDS team.

A page describing [common issues](common_issues.md) will be extended as new issues and their solutions are discovered.

## 8. Prepare *CDDS operational simulation issue* for review & submission

Once the workflows for a particular package have completed update your *CDDS operational simulation issue* confirming that 
the Extract, Convert, QC and Transfer tasks have been completed.

- [x] Copy the request config file and any logs to the proc directory, e.g.
      ```
      cp mo_request_<runid>.cfg *.log $CDDS_PROC_DIR/
      ```

- [x] Add a comment to the *CDDS operational simulation issue* specifying the archived data is ready for submission, 
      and include the full path to your request configuration location or attach the request file to the issue.

- [x] Add the label `ready for submission` to the *CDDS operational simulation issue* and 
      assign it to Matthew Mizielinski by selecting this name from the list.

- [x] The issue will then be reviewed according to the [CDDS simulation review procedure](sim_review.md) by members of the CDDS team.


## 9. Run cdds_clean

!!!warning
    The `cdds_clean` tool is currently unavailable due to a bug in CDDS versions <=4.0.3 (fixed in CDDS v4.0.4).
    The process can be undertaken manually by.

    1. Entering the `data` directory for the specific "round" associated with your workflow.

        e.g. (cdds cmip7_processing dir)/(your username)/data/CMIP7/CMIP/UKESM1-3-LL_esm-piControl_r1i1p1f1/round-1

    2. Run this command:
    ```
        rm -rf input output
    ```

    3. Run `cylc clean (workflow name)` using the name of the workflow from this round of processing.

    The teardown process is now complete.

1. Once the approved issue has been returned to you following submission, please run `cdds_clean`. This deletes the contents of the data directory and runs a cylc clean on the workflow named in your request file, for the purpose of reducing unnecessary data storage. Type "yes" when prompted to confirm deletion:
    
       ```
       cdds_clean <path_to_your_request_file>
       ```

2. Update and close the *CDDS operational simulation issue*.
  

## Appendix A: Extension of published data

It is possible to extend datasets through subsequent runs of additional packages. To extend a simulation, follow these steps:
!!!note

    As of CDDS v4.0.9, CDDS cannot submit dataset extensions to CEDA for publication. Development of this capability is planned for early 2027; queued extension submissions will be processed once it is available.

1. Modify the simulation metadata entry via [this form](https://github.com/UKNCSP/CDDS-simulation-metadata/issues/new?template=modify_workflow_metadata.yml) to extend the time range
2. Generate a [new request file](https://github.com/UKNCSP/CDDS-simulation-metadata/issues/new?template=generate_request_file.yml)
3. Modify the `start_date` field in the `[data]` section to be the previous end of the simulation,  e.g. if extending a `scen7-h` simulation to end in 2150 rather than 2101 the start_date field in the new request MUST be `2101-01-01`.
4. Generate the internal variable lists with the inverted inventory check enabled:
   ```bash
   prepare_generate_variable_list <path_to_your_request.cfg> --invert_inventory_check
   ```
5. Process as usual, but please ensure that the `extension` label is applied to the issue.
6. Following submission the CDDS team will need to prepare an Errata to declare why a second dataset has been published.


## Appendix B: Extension of unpublished data

If processing is large it may be sensible to break a long time series into multiple request files each handling a shorter period of time. This is particularly relevant for the high resolution models where processing of 150 years of ocean or high frequency atmosphere data may take weeks to complete.

If attempting this please ensure that each request file has the same `data_version` value in the `[data]` section of the request, and note that CDDS does not allow archiving where there is a gap to existing data. For example if there is data in MASS for 1850-1950 it is not possible to archive data for 1960-1970 before data for 1950-1960 has been archived.

If you feel that you need to use this method please contact the CDDS team for advice.


