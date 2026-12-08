# Sliptonic's Documentation Test Bed. The work on one component is in its folder:
#   make -C cam facts generate lint status
#   make -C sheetdesign facts generate figures lint status
PYTHON ?= python3

.PHONY: site site-en lint

# The whole site, from the branches of this clone: English and the languages of the CAM wiki.
site:
	$(PYTHON) tools/build.py --local

# English only: faster.
site-en:
	$(PYTHON) tools/build.py --local --langs ""

lint:
	$(MAKE) -C cam lint
	$(MAKE) -C sheetdesign lint
