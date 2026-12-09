#!/bin/bash

# Checks to see if the region file and header file have been input
if [ $# -ne 2 ]; then # If the number of command-line args is NOT EQUAL to 2 / $# holds the count of arguments
    echo "Usage: $0 <region_file> <header_file>" # Prints message telling how to run script properly
    echo "Run from directory containing data"
    exit
fi # Used to close the if block

# locate and source configuration file
#pipedir=${0%/*} # uses parameter expansion to remove everything in path $0 after the last /, leaving just the directory 
# EX: if $0 is /home/user/scripts/myscript.sh, then pipedir becomes /home/user/scripts
pipedir=/home/bgordo11/pipeline/pip3line # hardcoding pipedir for now
regdir=/home/bgordo11/pipeline/regfiles
datadir=/home/bgordo11/pipeline/data/2019refim/MISHAPS_F1_N31_r/2019-06-30
photastdir=/home/bgordo11/pipeline/data/photastfiles
#echo "Pipedir is $pipedir" 
source $pipedir/asteroid_pip2options.sh #sources the file pip2options.sh, located in same directory as this script

############# Options ###############
field=MISHAPS_F1 #looking at F1 field
############# Options ###############

## FILENAME CLEANUP ##

# assign first and second command-line argument to variables
regfile=$1
headfile=$2

nopath_regfile=${regfile##*/} # removes path from region file, used for grep later
astname=${nopath_regfile%.reg} # removes the .reg extension from region file, used for file lookup later
echo Astname: $astname

read nname chip night cfirst linked < <(grep $astname $headfile) # uses grep to find line in headfile that contains astname, then uses read to split that line into 5 vars
first=${cfirst#conv_} # removes prefix conv_ from cfirst, and stores result as var 'first'
echo First: $first 


filter=$(echo $first | perl -pne s'/_/ /g; s/\./ /g' | awk '{print $(NF-3)}') # replaces underscores and periods with perl, uses awk to extract third to last word (the filter used) from result
#read conv c4d dday ttime ooi filter v1 cchip rest < <(echo $first | perl -pne s'/_/ /g; s/\./ /g')

echo $chip $first $filter $night # check to see if variables were processed correctly

## THE PIPELINE ##

# Setup paths and the reference image
curdir=$(pwd) # directory where we ran the script (should be pipe3line)
datadir=${curdir%/*}/data/2019refim/MISHAPS_F1_N31_r/2019-06-30 # strips off last two directories to get to /data directory
echo Datadir: $datadir
isisdir=$pipedir/isis/decam # location of ISIS decam directory
refimage=conv_ref.fits

# Clean up old files before starting
rm -f $astname.phot.data.1 $regfile.proc dates.tmp
rm -f $photastdir/$astname.photast*
rm -f $datadir/photast*

# Uses perl to update paths in the ISIS (integrated software for imagers and spectrometers) config file using current wd and refim
perl -i -pne 's#^MRJ_DIR.+$#MRJ_DIR\t'${isisdir%/*}'\tInstallation directory#; \  
    s#^CONFIG_DIR.+$#CONFIG_DIR\t'$isisdir'\tWhere to find the "config" files#; \
    s#^IM_DIR.+$#IM_DIR\t'$datadir'\tDirectory with the images#; \
    s#^INFILE.+$#INFILE\t'$datadir'/dates\tDates of the frames#; \
    s#^REFERENCE.+$#REFERENCE\t'$datadir/$refimage'\tReference image for astrometry#; \
    s#^REF_STACK.+$#REF_STACK\t'$datadir/$refimage'#; \
    s#^REF_SUB.+$#REF_SUB\t'$datadir/$refimage'\tReference image for subtraction#; \
    s#^VARIABLES.+$#VARIABLES\t'$curdir'/phot.data\tCoordinates of objects#' $isisdir/process_config


# Filters through holdings file to get image dates/filenames, then apends the chip to the file name
awk -v first=${first%_[NS]*.fits} '{if($1 ~ first){start=1}; if(start==1) print $1,$2}' ${curdir}/${field}_${filter}.good.holdings | perl -pne 's/\.fits\.fz/_'$chip'.fits/g' > dates.tmp
# awk -v first=${first%_[NS]*.fits} '{if($1 ~ first){start=1;t0=$2}; if(start==1&&$2<t0+0.6) print $1,$2}' ${curdir}/${field}_${filter}.good.holdings | perl -pne 's/\.fits\.fz/_'$chip'.fits/g' > dates.tmp

# Grabs regions from .reg files (referenced as regfile earlier) and filters out small circles that are too small
grep '^circle' $regfile | perl -pne 's/circle\(//g; s/,/ /g; s/\)/ /g' | awk '$3>1{print $0}' > $regfile.proc 

# Combines image dates with region coords, then puts this into a photometry file
paste dates.tmp $regfile.proc | awk 'NF>=5{printf("%8.3f %8.3f %5.0f %5.0f %s 1 0\n",$3,$4,$3,$4,$2)}' > $astname.phot.data.1

# Check to see if photometry has same number of entries as the dates file (essentially, did we grab all of our images)
head -n$(wc -l $astname.phot.data.1 | awk '{print $1}') dates.tmp > $datadir/dates
# Removes old photometry results
#rm -f *.photast
#rm -f $datadir/dates # Clear the dates file to avoid appending old data
#cd $photastdir
#rm -f *.photast *.tmp
cd $curdir

# Copy new photometry data to the ISIS pipeline
cp $astname.phot.data.1 $isisdir/phot.data

## RUN AND ANALYZE THE ASTROMETRY ##

cd $isisdir # navigate to decam directory
./astrom.csh # Executes the astrometry pipeline script from ISIS
cd $curdir 

# Filter astrometry results for good matches: selects lines where the first two columns (coordinates) are within 0.0001 units of each other
cat $datadir/photast*|awk 'sqrt(($1-$2)*($1-$2))<.0001{print $0}' > $photastdir/$astname.photast.tmp #comparing what 2 columns?
paste $photastdir/$astname.photast.tmp $regfile.proc > $photastdir/$astname.photast # combines this with regions data and gives final output
#paste $curdir/phot.data.tmp $regfile.proc > $astname.photast # combines this with regions data and gives final output

# Takes raw astrometry data and converts to format for orbit fitting/tracking
~/pipeline/pip3line/convert.sh $astname # Appends RA/Dec (in degress) to .photast files
python3 ~/pipeline/pip3line/all_fits.py $astname 1 # Uses all_fits.py to fit the astrometry (for either first pass fit or optimized fit? Look into this)
~/pipeline/pip3line/convert.sh $astname # Converts new optimized positions from all_fits.py into RA/Dec, and updates the .txt files

# converts .txt files (with RA/Dec and region sizes) to format for fitting/tracking/MPC and stores this in asteroid_tracking.txt
#~/pipeline/pip3line/astreg2phot2.sh $astname.txt asteroid_tracking.txt #Comment out for now

## Putting astreg2phot2.sh content here directly ##

echo astreg running second iteration

echo $chip $first $filter $night

curdir=$(pwd)
echo Curdir: $curdir

paste $photastdir/$astname.photast.tmp $regfile > $photastdir/${astname}_2.photast

#creates photast file for optimized positions with RA and Dec in degrees appended to the last two columns
astref=MISHAPS_F1_N31_r # hard coded for now    
transform=$datadir/../$astref.ref.obj.gaia.transform
echo Transform for second iteration: $transform
~/pipeline/pip3line/xy2sky.sh $datadir/../$astref.ref.fits $photastdir/${astname}_2.photast 7 $datadir/../$astref.ref.obj.gaia.transform > $photastdir/${astname}_2RAdec.photast # Does the same but for the optimized positions. Both use GAIA transforms

#runs all_fits.py for the second iteration
python3 ~/pipeline/pip3line/all_fits.py $astname 2
