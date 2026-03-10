# watts-next
P16 Days: Use case breakout session  

## Setting up the environment and running the `python` scripts

This `Python` project has been created and managed using the `uv` tooling. The documentation of `uv` can be found [here](https://docs.astral.sh/uv/). We highly recommend you install it in order to be able to work with this repository without any hassle, by following the instructions described after.

* Clone the repository:

        git clone git@gitlab.inria.fr:p16-projects/instructions_benchmarks/puncc.git

* Change directory to the `watts-next` directory

        cd watts-next

* Create the `Python` environment. `uv` will do all the heavy lifting (installing dependencies with the same versions as in the tests we performed)

        uv sync

A few words on how it works: `uv` will use the information stored in the following files :

  * `.python-version`: which `python` version to use (`3.13` for instance).
  * `pyproject.toml`: project metadata that you can edit manually or using `uv ...` commands.
  * `uv.lock`: the `lockfile`. This is the file that specifies which versions of librairies were used during the development of our benchmarks. DO NOT EDIT IT MANUALLY, let `uv` do the job.

`uv sync` will install the packages using the info from the lockfile into the project environment.

* Run the script using one of the two following method:
    * `uv run python script_wanted.py` for uninteractive execution. 
    * for "interactive" execution, you can do `uv run ipython`, then input `%run script_wanted.py` into `ipython`.

Note that prefixing the command with `uv run ...` is needed, as it will call the librairies installed **within** the project environment. The project environment is stored within the folder of the project, and is thus local; this is different from the way `pyenv` handles environments (which are activable from anywhere in the filesystem).

## TODO?

* Find a way to store the datasets used so that everyone can have access to them easily. We could setup a remote share (e.g `Slices`), and write a snippet code to download from it (e.g, `from package.datasets load_data`).

## Ideas

### Including `shapash` into the use-case

At the moment, `shapash` only handles tabular data. An idea to integrate `shapash` could be to model the time series used as `ARIMA` processes, which only have a handful of parameters. Then, according to the tasks decided upon, we could evaluate using `shapash` how those `ARIMA` parameters influence the results of the tasks.
