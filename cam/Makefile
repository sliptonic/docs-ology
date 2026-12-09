FREECAD ?= $(HOME)/FreeCAD/build/bin/FreeCAD
PYTHON ?= python3
# The workbench in the FreeCAD source tree. The default is ~/FreeCAD/<source_root of structure.yml>.
DOC_SOURCE ?= $(HOME)/FreeCAD/src/Mod/CAM
export DOC_SOURCE

.PHONY: facts generate figures lint status site all

# Read the facts of the workbench from a running FreeCAD, with an empty user folder.
facts:
	rm -rf build/facts-home && mkdir -p build/facts-home facts
	FREECAD_USER_HOME=$(CURDIR)/build/facts-home xvfb-run -a -s "-screen 0 1920x1080x24" $(FREECAD) tools/extract_facts.py
	@cat facts/extract.log

# Make the navigation, the stubs, and the generated reference content.
generate:
	$(PYTHON) ../tools/generate.py

# Make the figures that come from scripts (tools/figures/*.py), with an empty user folder. Then
# put the new panel captures on their reference pages, and the command icons before the menu paths.
figures:
	rm -rf build/figure-home && mkdir -p build/figure-home
	for script in tools/figures/panels.py tools/figures/views.py; do FREECAD_USER_HOME=$(CURDIR)/build/figure-home xvfb-run -a -s "-screen 0 1920x1080x24" $(FREECAD) $$script; done
	$(PYTHON) tools/figures/diagrams.py
	$(PYTHON) tools/place_panels.py
	$(PYTHON) ../tools/place_icons.py

lint:
	$(PYTHON) ../tools/lint.py

status:
	$(PYTHON) ../tools/status.py

# Build the whole test bed site (all components and versions) into ../build/site.
site:
	$(MAKE) -C .. site

all: facts generate lint site
