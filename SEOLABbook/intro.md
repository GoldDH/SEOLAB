# Welcome to SEOLAB Tutorials

**S**eashore **Er**osion modelling framework built in xarray-sim**LAB**.

SEOLAB is a Python-based modelling framework for simulating the long-term evolution of rocky coastlines. It is designed to benchmark different coastal erosion models under consistent settings, making it easy to compare model behaviours and test new erosion laws within the same workflow.

## What is SEOLAB?

SEOLAB is built on top of [xarray-simlab](https://xarray-simlab.readthedocs.io/), a powerful Python library for building modular, process-based simulation models. By combining xarray-simlab's modular architecture with a set of ready-to-use coastal erosion processes, SEOLAB provides:

- **A consistent modelling environment** — run different erosion models under the same grid, boundary, and sea-level conditions
- **Modular process design** — mix and match erosion processes (wave erosion, weathering, uplift, sea-level change) to build your model
- **xarray-based interface** — configure and run simulations using `xarray.Dataset`, making it easy to handle inputs, outputs, and post-processing
- **Extensibility** — plug in your own erosion law with minimal code

## How to Use These Tutorials

These tutorials are designed to guide you from the basics of xarray-simlab all the way to running and customizing SEOLAB models.

**Chapter 1: xarray-simlab Tutorial** 
Start here if you are new to xarray-simlab. This {doc}`chapter <chapter1_xsimlab>` covers the core concepts of process-based modelling — processes, variables, model assembly, and simulation setup — using simple toy examples.

**Chapter 2: SEOLAB Framework Tutorial**
Once you are familiar with xarray-simlab, this {doc}`chapter <chapter2_overview>` walks you through the SEOLAB framework. You will learn how to run pre-built models with various input variables settings, visualize and interpret simulation outputs.

**Chapter 3: Try with your own model**
Now it is time to install your own model into the framework and expand your own coastal erosion system. Example {doc}`exercise <chapter3_expansion>` with Trenhaile (2000) model will guide you to do this.

## Getting Started

To follow along with the tutorials, make sure you have SEOLAB installed:

```bash
pip install seolab
```

Then clone this repository and launch JupyterLab:
**Not ready yet**
```bash
git clone https://github.com/your-repo/SEOLAB.git # Update this after change it public
cd SEOLAB
jupyter lab
```

```{note}
All code cells in these tutorials are executable. You can run them interactively in JupyterLab.
```
