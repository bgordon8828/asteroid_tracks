# ???
ogle=~/ogle
nfmax=100

##### DIRECTORIES #####
# PROGRAM LOCATIONS
fitshdir=/usr/local/bin
gnuplot=/usr/bin/gnuplot
ds9=/usr/local/bin/ds9
isisdir=$pipedir/isis/decam
isisbin=$pipedir/isis/bin

# INPUT DATA LOCATIONS
imagedir=/media/DATA/mishaps/images
refdir=/media/DATA/mishaps/ref
lcdir=/media/DATA/mishaps/lc
isodir=/media/DATA/mishaps/isochrones
modeldir=/media/DATA/mishaps/JKTEBOP_Models
refimage=ref.fits
md5sum=md5sum.csv

# WORKING DIRECTORIES
workdir=/home/bgordo11/pipeline #/pip3line local workdir
lcworkdir=/home/bgordo11/pipeline

# DATA PRODUCT LOCATIONS
outdir=/media/DATA/mishaps/processed
maskdir=/work/acrisp3/mishaps/ref/mask_files
canddir=/media/DATA/mishaps/candidates
gaiadir=/media/DATA/mishaps/gaia_query
rmsdir=/media/DATA/mishaps/rms_plots
seddir=/media/DATA/mishaps/sed_fits

##### HPC-RELATED #####
# PBS VARS
allocation=hpc_mishaps03

# MODULES
pythonmodule=python/3.8.5-anaconda
intelmodule=intel/19.0.5

##### INSTRUMENT/OBSERVATION INFO #####
instrument=DECam
latitude=-70.81489d
longitude=-30.16606d
altitude=2215.0m 
goodchips=MISHAPS_goodchips.txt
nfilters=2
goodfilters=MISHAPS_goodfilters.txt

##### COLUMN NUMBERS #####
# LIGHTCURVE COLS (original + detrended)
tcol=12 
magcol=15
errcol=16
dtrtcol=1
dtrmagcol=2
dtrerrcol=3

# CMD COLS
cmdracol=2
cmddeccol=3

declare -A cmdx
cmdx=( ["r"]=16 ["VR"]=27 ["z"]=5 )

declare -A cmdy
cmdy=( ["r"]=17 ["VR"]=28 ["z"]=6 )

declare -A cmdm
cmdm=( ["r"]=18 ["VR"]=29 ["z"]=7 )

declare -A cmdq
cmdq=( ["r"]=21 ["VR"]=32 ["z"]=10 )

##### SCRIPT VARIABLES #####
# CALPHOT
# Minimum magnitude for DIA-PSF photometry calibration
declare -A cmdcalmmin
cmdcalmmin=( ["r"]=16.5 ["VR"]=17.0 ["z"]=17.2 )

declare -A cmdcalmrange
cmdcalmrange=( ["r"]=16.5 ["VR"]=16.5 ["z"]=16.5 )

# TRANSIT SEARCH
# Cuts for transit search
snrcut=7.0
depthcut=-0.1

##### MISC #####
usepigz=16
