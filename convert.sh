#!/bin/bash

### This script processes photometry data for an asteroid by converting pixel coords to RA/Dec 
### for both initial and optimized positions. Files are then created to be used by all_fits.py and to_mpc.py

# Check to see if only the asteroid name is used as input
if [ $# -ne 1 ]; then
    echo "Usage: $0 <asteroid_name>"
    echo "Run from directory containing data"
    exit
fi

# Declaring variables 
astname=$1

curdir=$(pwd)
refimage=conv_ref.fits
# refimage=${curdir##*/}.ref.fits
# curdir=${refimage%.ref.fits} #strips .ref.fits from name to get just the image name
regdir=/home/bgordo11/pipeline/regfiles
photastdir=/home/bgordo11/pipeline/data/photastfiles
datadir=/home/bgordo11/pipeline/data/2019refim/MISHAPS_F1_N31_r/2019-06-30
astref=MISHAPS_F1_N31_r

# Creates new photast file using xy2sky.sh with RA and Dec in degrees appended to the last two columns (used in the all_fits.py)
~/pipeline/pip3line/xy2sky.sh $datadir/../$astref.ref.fits $photastdir/$astname.photast 7 $datadir/../$astref.ref.obj.gaia.transform > $photastdir/${astname}_1RAdec.photast

##LOOK INTO THE DIFFERENCE BETWEEN ABOVE AND BELOW LINES with ##
~/pipeline/pip3line/xy2sky.sh $datadir/../$astref.ref.fits $photastdir/${astname}_2.photast 7 $datadir/../$astref.ref.obj.gaia.transform > $photastdir/${astname}_2RAdec.photast # Does the same but for the optimized positions. Both use GAIA transforms

# could see which fit has lower dispersion from straight line fit
# 1 is unweighted
# 2 is psf weighted 


## Below script could Potentially be removed ##

################################################
## Extract Pixel coords and convert to RA/Dec ##
################################################

# extract columns with pixel data (ID, x pixel position, y pixel position)
awk '{print $1, $7, $8}' $photastdir/$astname.photast > $photastdir/${astname}_1xy.txt

## Chunk used to convert to formatting needed for MPC submission ##

xy2sky -aijd -n 7 $refimage @$photastdir/${astname}_1xy.txt > $photastdir/${astname}_delete.txt # REPLACE xy2sky with the .sh version above for more updated sky coordinates
grep -v '^ *$' $photastdir/${astname}_delete.txt > $photastdir/${astname}_1RAdec.txt
# run skycoor for RA and Dec in degrees (needed for to_mpc.py/ submission to Minor Planet Center)
#awk '{print $1, $2}' ${astname}RAdec.txt > ${astname}RAdec_deg.txt
skycoor -j @$photastdir/${astname}_1RAdec.txt > $photastdir/${astname}_1RAdec_deg.txt

#######################################################
## Now do the same thing but for optimized positions ##
#######################################################

# Could potentially move line 27 down here for better organization but TBD...

#extract columns with pixel data for optimized positions
awk '{print $1, $7, $8}' ${astname}_2.photast > ${astname}_2xy.txt

#run xy2sky, creates text file with RA and Dec data for optimized positions
xy2sky -aijd -n 7 $refimage @${astname}_2xy.txt > ${astname}_delete.txt
grep -v '^ *$' ${astname}_delete.txt > ${astname}_2RAdec.txt

#run skycoor for RA and Dec in degrees (needed for to_mpc.py) for optimized positions
skycoor -j @${astname}_2RAdec.txt > ${astname}_2RAdec_deg.txt

# combines optimized x/y positions (from all_fits.py) with the region size for astrometry
awk '{print $17}' $astname.photast > ${astname}regionsize_delete.txt # use diff name for testing (added ${astname} for unique identifier)
paste ${astname}_deleteme.txt ${astname}regionsize_delete.txt > ${astname}.txt 				#deleteme file comes from all_fits.py

#concatenates optimized positions for x and y into the same file (_optx and _opty come from the all_fits.py)
paste ${astname}_optx.txt ${astname}_opty.txt regionsize.txt > ${astname}.txt  		#this is done within this all_fits.py
