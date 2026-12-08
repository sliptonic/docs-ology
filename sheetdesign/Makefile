FREECAD ?= $(HOME)/FreeCAD/build/bin/FreeCAD
PYTHON ?= python3
DOC_SOURCE ?= $(HOME)/FreeCAD/src/Mod/SheetDesign
export DOC_SOURCE

# An animation from the frames of build/frames/<name>: 15 frames in a second, 720 pixels wide.
define gif
ffmpeg -v error -y -framerate 15 -i build/frames/$(1)/%03d.png -vf "scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" -loop 0 modules/ROOT/images/$(2)
endef

.PHONY: facts generate figures lint status site all

# Read the facts of the workbench from a running FreeCAD.
facts:
	xvfb-run -a $(FREECAD) tools/extract_facts.py
	@cat facts/extract.log

# Make the navigation, the stubs, and the generated reference content.
generate:
	$(PYTHON) ../tools/generate.py

# Make the figures that come from scripts (tools/figures/*.py). FreeCAD runs with an empty
# user folder, thus the figures have the default theme and the default preferences.
figures:
	rm -rf build/figure-home facts/figures.log && mkdir -p build/figure-home
	for script in tools/figures/*.py; do case $$script in *diagrams.py) python3 $$script;; *) FREECAD_USER_HOME=$(CURDIR)/build/figure-home xvfb-run -a -s "-screen 0 1920x1080x24" $(FREECAD) $$script;; esac; done
	@cat facts/figures.log
	mkdir -p modules/ROOT/images/index modules/ROOT/images/how-to/check-the-fold
	$(call gif,fold-tray,index/fold.gif)
	$(call gif,fold-coupled,how-to/check-the-fold/coupled.gif)
	find modules/ROOT/images -name "*.png" -not -name "panel*.png" -exec magick {} -trim +repage -bordercolor white -border 24 {} \;

lint:
	$(PYTHON) ../tools/lint.py

status:
	$(PYTHON) ../tools/status.py

# Build the whole test bed site (all components and versions) into ../build/site.
site:
	$(MAKE) -C .. site

all: facts generate lint site
