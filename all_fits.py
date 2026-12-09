import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import pandas as pd
import numpy as np
import sys
import scipy.stats as stats
from matplotlib.backends.backend_pdf import PdfPages

# Paths #
pathname = "/home/bgordo11/pipeline/pip3line/"
photastpath = "/home/bgordo11/pipeline/data/photastfiles/"
figurepath = "/home/bgordo11/pipeline/figures/"

# Check to see if both inputs are entered 
if len(sys.argv)!=3:
	print("usage: %s <asteroidname> <iteration>" % (sys.argv[0]))
	sys.exit()

print("all_fits.py running")

astname=sys.argv[1]
print("asteroid name =", astname)
iteration=sys.argv[2]

#############################
########## OPTIONS ##########
#############################

sigthresh=2 
field='MISHAPS_F1'
filter='r'

#############################

print("iteration =", iteration)

if iteration=="1":
	data = pd.read_csv(photastpath+astname+"_1RAdec.photast", sep = '\s+', header = None)
	#data = pd.read_csv(astname+".photast", sep = '\s+', header = None)
elif iteration=="2":	
	data = pd.read_csv(photastpath+astname+"_2RAdec.photast", sep = '\s+', header = None)


calib = pd.read_csv(pathname+"MISHAPS_F1_bothcal.txt", sep = '\s+', header = None)
header=pd.read_csv(pathname+"asteroid_tracking.txt", sep = '\s+', header = 0)

## exclude outliers based on z-score ##
z_scores = np.abs((data.iloc[:, [6,7]] - data.iloc[:, [6,7]].mean()) / data.iloc[:, [6,7]].std())
data = data[(z_scores < 3).all(axis=1)]



###############################
########## FUNCTIONS ##########
###############################

#quadratic fitting function
def quad(x, a, b, c):
	midtime=np.median(data.iloc[:,0])
	t=x-midtime
	return a*t*t + b*t + c
	
#linear fitting function
def lin(x, a, b):
	#midtime=np.median(x)
	#t=x-midtime
	midtime=np.median(data.iloc[:,0])
	t=x-midtime
	#t=x-2458660
	return a*t+b
	
#sinusoidal fitting function
def sin(x, a, b, c):
	per=86164.0905/24/3600
	#return a*np.sin((t*2*np.pi)/c+b)
	midtime=np.median(data.iloc[:,0])
	t=x-midtime
	return a*np.sin(t*2*np.pi/c)+b*np.cos(t*2*np.pi/c)
	
def quad_sin(x, a, b, c, d, e, f):
	return quad(x, a, b, c) + sin(x, d, e, f)
	
#function that searches for a string in a file
def search_string_in_file(file_name, string_to_search):
	line_number = 0
	line_with_data=[]
	with open(file_name, 'r') as read_obj:
		for line in read_obj:
			line_number += 1
			if string_to_search in line:
				line_with_data.append(line_number)
	return line_with_data

################################
##linewastname = search_string_in_file(pathname+"asteroid_tracking.txt", astname)[0] #
##chip = header.iloc[linewastname,1]
mishapsID = "F1_N31_r" #field + '_' + chip +'_' + filter

################################
########## X TIME FIT ##########
################################

## Do the fitting for x data ##

#x data points
tdata = data.iloc[:, 0]
xdata = data.iloc[:, 6]

################
### Quad fit ###
################

#initial guess
averageX=np.mean(xdata)
slope=(data.iloc[-1,6]-data.iloc[0,6])/(data.iloc[-1,0]-data.iloc[0,0])
aValue=0.1*slope
p0=[aValue, slope, averageX]

#perform quadratic curve-fit
xpopt, xpcov = curve_fit(quad, tdata, xdata, p0)
errorq=np.sqrt(np.diagonal(xpcov))


##################
### Linear fit ###
##################

#perform linear curve-fit
xpoptl, xpcovl = curve_fit(lin, tdata, xdata)
# print(poptl)

#calculates linear parameter error bars
errorl=np.sqrt(np.diagonal(xpcovl))


######################
### Sinusoidal fit ###
######################

#initial guess
p0 = [0.0005, 0.0005, 1.0]
xpopts, xpcovs = curve_fit(sin, tdata, xdata, p0)
errors=np.sqrt(abs(np.diagonal(xpcovs)))

#############################
### Quad + Sinusoidal fit ###
#############################

#initial guess 
p0=[xpopt[0]+0, xpopt[1]+0, xpopt[2]+0, 0.0005, 0.0005, 1.0]
try: 
#perform quad_sin fitting function
	xpoptsq, xpcovsq = curve_fit(quad_sin, tdata, xdata, p0)
	errorsq=np.sqrt(abs(np.diagonal(xpcovsq)))
except RuntimeError:
	pass
	

##################
#### Plotting ####
##################

fig = plt.figure(figsize=(18, 10))
ax=plt.subplot(2,1,1)

#plot data points
ax.plot(tdata, xdata, 'ko', label = 'data')

#plot linear fit
ax.plot(tdata, lin(tdata, *xpoptl), 'b', label='Linear Fit: a=%5.3f, b=%5.3f' % tuple(xpoptl))

#plot the fitted quadratic function
ax.plot(tdata, quad(tdata, *xpopt), 'r-', label='fit: a=%5.3f, b=%5.3f, c=%5.3f' % tuple(xpopt))

#plot the sinusoidal fit
ax.plot(tdata, sin(tdata, *xpopts), 'm--', label='Sin Fit: a=%5.3f, b=%5.3f, c=%5.3f' % tuple(xpopts))

#plot quad+sinusoidal fit
try: 
	ax.plot(tdata, quad_sin(tdata, *xpoptsq), 'g:', label='Quad+Sin Fit: a=%5.3f, b=%5.3f, c=%5.3f, d=%5.3f, e=%5.3f, f=%5.3f' % tuple(xpoptsq))
except NameError:
	pass

ax.set_xlabel('time', fontsize=14)
ax.set_ylabel('x', fontsize=14)
ax.set_title('xPosition-Time ('+astname+'_iter'+iteration+')', fontsize=16)
ax.legend()

### Residual plotting ###
ax2=plt.subplot(2,1,2)
ax2.plot(tdata, xdata-lin(tdata, *xpoptl), 'b', label='Linear')
ax2.plot(tdata, xdata-quad(tdata, *xpopt), 'r-', label='Quad')
ax2.plot(tdata, xdata-sin(tdata, *xpopts), 'm--', label='Sin')
try: 
	ax2.plot(tdata, xdata-quad_sin(tdata, *xpoptsq), 'g:', label='Quad+Sin')
except NameError:
	pass
ax2.set_xlabel('time', fontsize=14)
ax2.set_ylabel('Residuals', fontsize=14)
ax2.set_title('xPosition-Time Residuals ('+astname+'_iter'+iteration+')', fontsize=16)
ax2.legend()

## Optimization ## 
#creates a list of optimized positions
opt_position=[]
n=len(tdata)
if iteration=="1":
	for i in tdata:
		#opt_position.append(np.interp(i, tdata, ydata))
		#opt_position.append(ypopt[0]*i*i + ypopt[1]*i + ypopt[2])
		opt_position.append(quad(i, *xpopt))				#for quadratic fit without subtracting linear component
	#for i in range(0,n):	
		#opt_position.append(quad(tdata[i], *ypopt)-l[i])		#for quadratic fit minus linear component
	
#converts optimized positions to strings
if iteration=="1":
	opt_position = ["%.8f" % i for i in opt_position]

#creates a text file with optimized positions using the model
if iteration=="1":
	f=open(astname+'_opty.txt','w')
	for element in opt_position:
		f.write(element)
		f.write('\n')
	f.close()



#converts linear fit pixels to arcseconds
xpoptl[0]=xpoptl[0]*0.2637
xpoptl[1]=xpoptl[1]*0.2637
errorl[0]=errorl[0]*0.2637
errorl[1]=errorl[1]*0.2637

#converts linear parameters and error bars to strings
xpoptl_str = ["%.8f" % i for i in xpoptl]
errorl_str = ["%.8f" % i for i in errorl]

#creates an array of residuals
#n=len(xdata)
#residuals=[]
#for i in range(0,n):
#	residuals.append(xdata[i]-quad(tdata[i], *popt))
residuals=xdata-quad(tdata, *xpopt)

#passes residuals through median absolute deviation function
series = pd.Series(residuals)
mad=series.map(lambda x: np.median(np.abs(x - np.median(x)))) # calculate MAD
badx=np.abs(residuals)>sigthresh*mad
outdata=data.copy()
outdata.insert(len(outdata.columns), 'badx'+iteration, badx)


plt.savefig(figurepath+f'{astname}_'+f'iter{iteration}'+'_timefitx.pdf')
plt.tight_layout()
# plt.show()
plt.close()

################################
########## Y TIME FIT ##########
################################

## Do the fitting for y data ##

#y data points
tdata = data.iloc[:, 0]
ydata = data.iloc[:, 7]

################
### Quad fit ###
################

#initial guess
averageY=np.mean(ydata)
slope=(data.iloc[-1,7]-data.iloc[0,7])/(data.iloc[-1,0]-data.iloc[0,0])
aValue=0.1*slope
p0=[aValue, slope, averageY]

################
### Quad fit ###
################
ypopt, ypcov = curve_fit(quad, tdata, ydata, p0)
errorq=np.sqrt(np.diagonal(ypcov))

##################
### Linear fit ###
##################

#perform linear curve-fit
ypoptl, ypcovl = curve_fit(lin, tdata, ydata)
errorl=np.sqrt(np.diagonal(ypcovl))

######################
### Sinusoidal fit ###
######################

ypopts, ypcovs = curve_fit(sin, tdata, ydata)
errors=np.sqrt(abs(np.diagonal(ypcovs)))

#############################
### Quad + Sinusoidal fit ###
#############################

#initial guess 
p0=[ypopt[0], ypopt[1], ypopt[2], ypopts[0], ypopts[1], ypopts[2]]
try:
    ypoptsq, ypcovsq = curve_fit(quad_sin, tdata, ydata, p0)
    errorsq=np.sqrt(abs(np.diagonal(ypcovsq)))
except RuntimeError:
    pass

##################
#### Plotting ####
##################

fig = plt.figure(figsize=(18, 10))
ax=plt.subplot(2,1,1)

#plot data points
ax.plot(tdata, ydata, 'ko', label = 'data')

#plot linear fit
ax.plot(tdata, lin(tdata, *ypoptl), 'b', label='Linear Fit: a=%5.3f, b=%5.3f' % tuple(ypoptl))

#plot the fitted quadratic function
ax.plot(tdata, quad(tdata, *ypopt), 'r-', label='fit: a=%5.3f, b=%5.3f, c=%5.3f' % tuple(ypopt))

#plot the sinusoidal fit
ax.plot(tdata, sin(tdata, *ypopts), 'm--', label='Sin Fit: a=%5.3f, b=%5.3f, c=%5.3f' % tuple(ypopts))

#plot quad+sinusoidal fit
try:
    ax.plot(tdata, quad_sin(tdata, *ypoptsq), 'g:', label='Quad+Sin Fit: a=%5.3f, b=%5.3f, c=%5.3f, d=%5.3f, e=%5.3f, f=%5.3f' % tuple(ypoptsq))
except NameError:
    pass

ax.set_xlabel('time', fontsize=14)
ax.set_ylabel('y-position', fontsize=14)
ax.set_title('yPosition-Time ('+astname+'_iter'+iteration+')', fontsize=16)
ax.legend()

### Residual plotting ###
ax2=plt.subplot(2,1,2)
ax2.plot(tdata, ydata-lin(tdata, *ypoptl), 'b', label='Linear')
ax2.plot(tdata, ydata-quad(tdata, *ypopt), 'r-', label='Quad')
ax2.plot(tdata, ydata-sin(tdata, *ypopts), 'm--', label='Sin')
try:
    ax2.plot(tdata, ydata-quad_sin(tdata, *ypoptsq), 'g:', label='Quad-Lin')
except NameError:
    pass
ax2.set_xlabel('time', fontsize=14)
ax2.set_ylabel('Residuals (data - fit)', fontsize=14)
ax2.set_title('yPosition-Time Residuals ('+astname+'_iter'+iteration+')', fontsize=16)
ax2.legend()

plt.savefig(figurepath+f'{astname}_'+f'iter{iteration}'+'_timefity.pdf')
plt.tight_layout()
plt.close()

## Optimization ## (Commented out for now)
#creates a list of optimized positions
opt_position=[]
n=len(tdata)
if iteration=="1":
	for i in tdata:
		#opt_position.append(np.interp(i, tdata, xdata))
		#opt_position.append(popt[0]*i*i + popt[1]*i + popt[2])
		opt_position.append(quad(i, *ypopt))				#for quadratic fit without subtracting linear component
	#for i in range(0,n):	
		#opt_position.append(quad(tdata[i], *popt)-l[i])		#for quadratic fit minus linear component
	
#converts optimized positions to strings
if iteration=="1":
	opt_position = ["%.8f" % i for i in opt_position]

#creates a text file with optimized positions using the model
if iteration=="1":
	f=open(astname+'_optx.txt','w')
	for element in opt_position:
		f.write(element)
		f.write('\n')
	f.close()


### NOT SURE WHAT THIS IS FOR YET ###

# #converts linear fit pixels to arcseconds
# Convert linear fit parameters from pixels to arcseconds using the plate scale (0.2637 arcsec/pixel)
ypoptl[0]=ypoptl[0]*0.2637
ypoptl[1]=ypoptl[1]*0.2637
errorl[0]=errorl[0]*0.2637
errorl[1]=errorl[1]*0.2637

# #converts linear parameters and error bars to strings
ypoptl_str = ["%.8f" % i for i in ypoptl]
yerrorl_str = ["%.8f" % i for i in errorl]

#creates an array of residuals
# n=len(ydata)
# residuals=[]
# for i in range(0,n):
# 	residuals.append(ydata[i]-quad(tdata[i], *ypopt))
residuals=ydata-quad(tdata, *ypopt)

#passes residuals through median absolute deviation function
series = pd.Series(residuals)
mad=series.map(lambda x: np.median(np.abs(x - np.median(x)))) # calculate MAD
bady=np.abs(residuals)>sigthresh*mad
outdata=data.copy()
outdata.insert(len(outdata.columns), 'bady'+iteration, bady)



###############################################
########## MERGE OPTIMIZED POSITIONS ##########
###############################################

if iteration=="1":
	with open(astname+'_deleteme.txt', 'w') as file3:
		with open(astname+'_optx.txt', 'r') as file1:
			with open(astname+'_opty.txt', 'r') as file2:
				for line1, line2 in zip(file1, file2):
					print (line1.strip(), line2.strip(), file=file3)
   

################################
########## PHOTOMETRY ##########
################################

plt.figure()

#defines flux data
fluxData=data.iloc[:,2]
tData=data.iloc[:,0]

#passes directory through the search_string_in_file function
matched_line = search_string_in_file(pathname+"MISHAPS_F1_bothcal.txt", mishapsID)
matched_line=int(matched_line[0])

#exclude outliers
zscore=stats.zscore(fluxData)
data=data[zscore<1.25]
fluxData=data.iloc[:,2]
zscore=stats.zscore(fluxData)
data=data[zscore>-1.25]
fluxData=data.iloc[:,2]
tData=data.iloc[:,0]

#converts flux to magnitude
row=matched_line-1
c=calib.iloc[row,1]
d=calib.iloc[row,3]
# photData=(c-d-2.5*np.log10(-fluxData))
photData=(c-d-2.5*np.log10(abs(fluxData)))

#converts uncertainties to magnitude
num=len(fluxData)
unc=(data.iloc[:,3]*2.5/(np.log(10)*abs(data.iloc[:,2])))
	
#plots photometry data 	
plt.errorbar(tData, photData, fmt='ko', yerr=unc)

#calculates mean magnitude and standard deviation of the magnitude
mean_mag=np.mean(photData)
std_mag=np.std(photData)
plt.axhline(mean_mag, color='gray', linestyle='--', alpha=0.7, label='Mean Mag: %6.3f' % (mean_mag))
plt.axhline(mean_mag+std_mag, color='b', linestyle=':', alpha=0.4, label='1 Std Dev: %6.3f' % (std_mag))
plt.axhline(mean_mag-std_mag, color='b', linestyle=':', alpha=0.4)

plt.legend(loc='best', fontsize =10)
plt.xlabel('time', fontsize=14)
plt.ylabel('magnitude', fontsize=14)
plt.title('Photometry ('+astname+'_'+iteration+')', fontsize=16)
plt.tight_layout()
plt.savefig(figurepath+f'{astname}_'+f'iter{iteration}'+'_photom.pdf')
plt.close()

## COMMENTED OUT FOR NOW ##

#appends mean magnitude and standard deviation to linparams_x file
##f=open("/mnt/c/Users/marzt/Documents/Research/"+astname+"linparams_"+iteration+"x.txt", "a")
##f.write(mean_mag+'\t'+std_mag+'\n')
##f.close()

#appends mean magnitude and standard deviation to linparams_y file
##f=open("/mnt/c/Users/marzt/Documents/Research/"+astname+"linparams_"+iteration+"y.txt", "a")
##f.write(mean_mag+'\t'+std_mag+'\n')
##f.close()

# Create a multi-page PDF with all plots on one page
pdf_name = figurepath+f'{astname}_'+f'iter{iteration}'+'_all_fits.pdf'
with PdfPages(pdf_name) as pdf:
	# fig = plt.figure(figsize=(16, 20))

	tdata = data.iloc[:, 0]
	xdata = data.iloc[:, 6]
	# X position-time fit
	xfit, ax1 = plt.subplots(figsize=(10, 12))
	# ax1 = plt.subplot(4, 2, 1)
	ax1.plot(tdata, xdata, 'ko', label = 'data')
	ax1.plot(tdata, lin(tdata, *xpoptl), 'b', label='Linear Fit: a=%5.3f, b=%5.3f' % tuple(xpoptl))
	ax1.plot(tdata, quad(tdata, *xpopt), 'r-', label='fit: a=%5.3f, b=%5.3f, c=%5.3f' % tuple(xpopt))
	ax1.plot(tdata, sin(tdata, *xpopts), 'm--', label='Sin Fit: a=%5.3f, b=%5.3f, c=%5.3f' % tuple(xpopts))
	try: 
		ax1.plot(tdata, quad_sin(tdata, *xpoptsq), 'g:', label='Quad+Sin Fit: a=%5.3f, b=%5.3f, c=%5.3f, d=%5.3f, e=%5.3f, f=%5.3f' % tuple(xpoptsq))
	except NameError:
		pass
	ax1.set_xlabel('time', fontsize=10)
	ax1.set_ylabel('x', fontsize=10)
	ax1.set_title('X Position-Time', fontsize=12)
	ax1.legend(fontsize=8)
	pdf.savefig(xfit)
	plt.close(xfit)
	
	# X residuals
	xresid, ax2 = plt.subplots(figsize=(10, 12))
	# ax2 = plt.subplot(4, 2, 2)
	ax2.plot(tdata, xdata-lin(tdata, *xpoptl), 'b', label='Linear')
	ax2.plot(tdata, xdata-quad(tdata, *xpopt), 'r-', label='Quad')
	ax2.plot(tdata, xdata-sin(tdata, *xpopts), 'm--', label='Sin')
	try: 
		ax2.plot(tdata, xdata-quad_sin(tdata, *xpoptsq), 'g:', label='Quad+Sin')
	except NameError:
		pass
	ax2.set_xlabel('time', fontsize=10)
	ax2.set_ylabel('Residuals', fontsize=10)
	ax2.set_title('X Position-Time Residuals', fontsize=12)
	ax2.legend(fontsize=8)
	pdf.savefig(xresid)
	plt.close(xresid)	

	tdata = data.iloc[:, 0]
	ydata = data.iloc[:, 7]
	# Y position-time fit
	yfit, ax3 = plt.subplots(figsize=(10, 12))
	# ax3 = plt.subplot(4, 2, 3)
	ax3.plot(tdata, ydata, 'ko', label = 'data')
	ax3.plot(tdata, lin(tdata, *ypoptl), 'b', label='Linear Fit: a=%5.3f, b=%5.3f' % tuple(ypoptl))
	ax3.plot(tdata, quad(tdata, *ypopt), 'r-', label='fit: a=%5.3f, b=%5.3f, c=%5.3f' % tuple(ypopt))
	ax3.plot(tdata, sin(tdata, *ypopts), 'm--', label='Sin Fit: a=%5.3f, b=%5.3f, c=%5.3f' % tuple(ypopts))
	try:
		ax3.plot(tdata, quad_sin(tdata, *ypoptsq), 'g:', label='Quad+Sin Fit: a=%5.3f, b=%5.3f, c=%5.3f, d=%5.3f, e=%5.3f, f=%5.3f' % tuple(ypoptsq))
	except NameError:
		pass
	ax3.set_xlabel('time', fontsize=10)
	ax3.set_ylabel('y', fontsize=10)
	ax3.set_title('Y Position-Time', fontsize=12)
	ax3.legend(fontsize=8)
	pdf.savefig(yfit)
	plt.close(yfit)
	
	# Y residuals
	yresid, ax4 = plt.subplots(figsize=(10, 12))
	# ax4 = plt.subplot(4, 2, 4)
	ax4.plot(tdata, ydata-lin(tdata, *ypoptl), 'b', label='Linear')
	ax4.plot(tdata, ydata-quad(tdata, *ypopt), 'r-', label='Quad')
	ax4.plot(tdata, ydata-sin(tdata, *ypopts), 'm--', label='Sin')
	try:
		ax4.plot(tdata, ydata-quad_sin(tdata, *ypoptsq), 'g:', label='Quad-Lin')
	except NameError:
		pass
	ax4.set_xlabel('time', fontsize=10)
	ax4.set_ylabel('Residuals', fontsize=10)
	ax4.set_title('Y Position-Time Residuals', fontsize=12)
	ax4.legend(fontsize=8)
	pdf.savefig(yresid)
	plt.close(yresid)
	
	# Photometry
	phot, ax5 = plt.subplots(figsize=(10, 12))
	# ax5 = plt.subplot(4, 1, 4)
	ax5.errorbar(tData, photData, fmt='ko', yerr=unc)
	ax5.axhline(mean_mag, color='gray', linestyle='--', alpha=0.7, label=f'Mean: {mean_mag:.3f}')
	ax5.axhline(mean_mag+std_mag, color='b', linestyle=':', alpha=0.4)
	ax5.axhline(mean_mag-std_mag, color='b', linestyle=':', alpha=0.4, label=f'1σ: {std_mag:.3f}')
	ax5.set_xlabel('time', fontsize=10)
	ax5.set_ylabel('magnitude', fontsize=10)
	ax5.set_title('Photometry', fontsize=12)
	ax5.legend(fontsize=8)
	pdf.savefig(phot)
	plt.close(phot)
	
	plt.tight_layout()
	# pdf.savefig(fig)
	plt.close()
