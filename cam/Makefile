FREECAD ?= $(HOME)/FreeCAD/build/bin/FreeCAD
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
	python3 tools/generate.py

# Make the figures that come from scripts (tools/figures/*.py), with an empty user folder.
figures:
	rm -rf build/figure-home && mkdir -p build/figure-home
	for script in tools/figures/*.py; do [ -e "$$script" ] || continue; FREECAD_USER_HOME=$(CURDIR)/build/figure-home xvfb-run -a -s "-screen 0 1920x1080x24" $(FREECAD) $$script; done

lint:
	python3 tools/lint.py

status:
	python3 tools/status.py

# Build the CAM versions alone into build/site (the published site is the hub, doc-testbed).
site:
	npx antora antora-playbook.yml

all: facts generate lint site
