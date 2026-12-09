#!/bin/bash

if [ $# -ne 2 ]; then
    echo "Usage: $0 <region_file> <header_file>"
    echo "Run from directory containing data"
    exit
fi

echo astreg running second iteration

#pipedir=${0%/*}
pipedir=/home/bgordo11/pipeline/pip3line # hardcoding pipedir for now

source $pipedir/asteroid_pip2options.sh

#############Options###############
field=MISHAPS_F1
filter=r
#############Options###############

datadir=${curdir%/*}/data/2019refim/MISHAPS_F1_N31_r/2019-06-30 # strips off last two directories to get to /data directory
# filedir=/project/marz746/astdata
# pip2dir=/home/marz746/pip2

regfile=$1
headfile=/project/marz746/astdata/$2

echo Regfile: $regfile

temp_astname=${regfile##*/}
astname=${temp_astname%.txt}

read nname chip night cfirst linked < <(grep $astname $headfile)
first=${cfirst#conv_}
filter=$(echo $first | perl -pne s'/_/ /g; s/\./ /g' | awk '{print $(NF-3)}')
#read conv c4d dday ttime ooi filter v1 cchip rest < <(echo $first | perl -pne s'/_/ /g; s/\./ /g')

echo $chip $first $filter $night

curdir=$(pwd)

echo Curdir: $curdir

isisdir=$HOME/pip2/isis/decam
refimage=${field}_${chip}_${filter}.ref.fits

echo Refimage: $refimage

#cp $refdir/$refimage $curdir
#cp $imagedir/* $curdir

#for i in kc_c4d_19*.tar
#do
#    tar -xf $i --strip-components 3
#done

perl -i -pne 's#^MRJ_DIR.+$#MRJ_DIR\t'${isisdir%/*}'\tInstallation directory#; \
    s#^CONFIG_DIR.+$#CONFIG_DIR\t'$isisdir'\tWhere to find the "config" files#; \
    s#^IM_DIR.+$#IM_DIR\t'$curdir'\tDirectory with the images#; \
    s#^INFILE.+$#INFILE\t'$curdir'/dates\tDates of the frames#; \
    s#^REFERENCE.+$#REFERENCE\t'$curdir/$refimage'\tReference image for astrometry#; \
    s#^REF_STACK.+$#REF_STACK\t'$curdir/$refimage'#; \
    s#^REF_SUB.+$#REF_SUB\t'$curdir/$refimage'\tReference image for subtraction#; \
    s#^VARIABLES.+$#VARIABLES\t'$curdir'/phot.data\tCoordinates of objects#' $isisdir/process_config

awk -v first=${first%_[NS]*.fits} '{if($1 ~ first){start=1}; if(start==1) print $1,$2}' /project/marz746/astdata/${field}_${filter}.good.holdings | perl -pne 's/\.fits\.fz/_'$chip'.fits/g' > dates.tmp

#grep '^circle' $regfile | perl -pne 's/circle\(//g; s/,/ /g; s/\)/ /g' | awk '$3>1{print $0}' > $regfile.proc 

paste dates.tmp $regfile | awk 'NF>=5{printf("%8.3f %8.3f %5.0f %5.0f %s 1 0\n",$3,$4,$3,$4,$2)}' > phot.data.tmp

head -n$(wc -l phot.data.tmp | awk '{print $1}') dates.tmp > dates

#paste $regfile.proc dates | awk '{printf("circle(%f,%f,%f) # text={%s}\n",$1,$2,$3,$4)}'
#head -n2 $regfile > 1region.reg
#cat tmpfile >> 1region.reg

rm photast*

cp phot.data.tmp ~/pip2/isis/decam/phot.data

cd ~/pip2/isis/decam/
./astrom.csh
cd $curdir
cat photast*|awk 'sqrt(($1-$2)**2)<.0001{print $0}' > $astname.photast.tmp


paste $astname.photast.tmp $regfile > ${astname}_2.photast

#creates photast file for optimized positions with RA and Dec in degrees appended to the last two columns
transform=${filedir}/${field}_${chip}_${filter}/${field}_${chip}_${filter}.ref.obj.gaia.transform
echo Transform for second iteration: $transform
${pip2dir}/xy2sky.sh $refimage ${astname}_2.photast 7 $transform > ${astname}_2RAdec.photast

#runs all_fits.py for the second iteration
python3 /home/marz746/pip2/all_fits.py $astname 2

#python ~/cfht-pip2/timefity_2.py $astname
#python ~/cfht-pip2/timefitx_2.py $astname
#python ~/cfht-pip2/fitphotom.py $astname

##~/pip2/convert.sh $astname 
##python3 ~/cfht-pip2/all_fits.py $astname 2
##~/pip2/convert.sh $astname 
