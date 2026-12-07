#!/usr/bin/env -S runvenv python3

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import scipy as sp
import scipy.optimize
import os

def StartFig(*args, **kwargs):
  fig = plt.figure(*args, **kwargs)
  plt.rcParams.update({'font.size': 18, 'text.usetex':True})
  return fig


def SaveFig(basename, setdir=None, store_setdir=['.']):
  import os
  if setdir is not None:
    store_setdir[0] = setdir

  if basename is None:
    return

  if os.sep in basename:
    pathname = basename
  else:
    pathname = os.path.join(store_setdir[0], basename)

  plt.savefig(pathname+'.png')
  plt.savefig(pathname+'.pdf')

def F(x, k, c):
  A = 1
  return A-c*(1-np.exp(-k*x**2))

def FA(x, k, c, A):
  return A-c*(1-np.exp(-k*x**2))

df = pd.read_csv('output_mixtral.csv', index_col=0)
df2 = pd.read_csv('output_llama2.csv', index_col=0)
StartFig()
data = df[['StandardAcc', 'ControlAcc', 'temp']].groupby('temp').mean()
(std_k, std_c, std_A), _ = sp.optimize.curve_fit(FA, data.index, data['StandardAcc'])
(con_k, con_c), _ = sp.optimize.curve_fit(F, data.index, data['ControlAcc'])
fit_x = np.linspace(0, 3.2, 500)
plt.plot(fit_x, FA(fit_x, std_k, std_c, std_A), '--', color='r')
#plt.plot(fit_x, FA(fit_x, std_k, std_c, std_A), color='r', label=f'${std_A:.2f} - {std_c:.2f} (1-e^{{-{std_k:.2f} T^2}})$')
plt.plot(data.index, data['ControlAcc'], 'x', color='b', label='Mixtral - Control')
plt.plot(data.index, data['StandardAcc'], 'o', color='r', label='Mixtral - Standard', markersize=5)
plt.plot(fit_x, F(fit_x, con_k, con_c), '--', color='b')
#plt.plot(fit_x, F(fit_x, con_k, con_c), color='b', label=f'$1 - {con_c:.2f} (1-e^{{-{con_k:.2f} T^2}})$')
#plt.vlines(0.8, 0, 1, 'k', linestyles='dotted', label='Default Temp.')
#plt.title('Accuracy vs Mixtral Temperature, All CB')

#plt.vlines(0.8, 0.06, 1, 'k', linestyles='dotted', label='Default Temp.')
plt.vlines(0.8, 0.067, 1.03, 'k', linestyles='dotted')
plt.vlines(0.8, -0.187, -0.151, 'k', linestyles='dotted')

data = df2[['StandardAcc', 'ControlAcc', 'temp']].groupby('temp').mean()
(std_k, std_c, std_A), _ = sp.optimize.curve_fit(FA, data.index, data['StandardAcc'])
(con_k, con_c), _ = sp.optimize.curve_fit(F, data.index, data['ControlAcc'])
fit_x = np.linspace(0, 3.2, 500)
plt.plot(fit_x, FA(fit_x, std_k, std_c, std_A), color='purple')
#plt.plot(fit_x, FA(fit_x, std_k, std_c, std_A), color='r', label=f'${std_A:.2f} - {std_c:.2f} (1-e^{{-{std_k:.2f} T^2}})$')
plt.plot(data.index, data['ControlAcc'], '+', color='green', label='Llama 2 - Control', markersize=8)
plt.plot(data.index, data['StandardAcc'], 's', color='purple', label='Llama 2 - Standard', markersize=4.5)
plt.plot(fit_x, F(fit_x, con_k, con_c), color='green')
#plt.plot(fit_x, F(fit_x, con_k, con_c), color='b', label=f'$1 - {con_c:.2f} (1-e^{{-{con_k:.2f} T^2}})$')
#plt.title('Accuracy vs Mixtral Temperature, All CB')

plt.xlabel('Temperature')
plt.ylabel('Accuracy')
plt.ylim(-0.19,1.05)
plt.legend(ncol=2, borderpad=0.3, borderaxespad=0.4, labelspacing=0.2, handlelength=0.8, columnspacing=1.1)
plt.tight_layout()
outfile = 'accuracy_temp_paper'
SaveFig(outfile)

os.system('pdfcrop --margins 4 '+outfile+'.pdf '+outfile+'_cr.pdf')
#os.system('pdftops -eps -passfonts -aaRaster yes '+outfile+'_cr.pdf')
import pymupdf
doc = pymupdf.open(outfile+'_cr.pdf')
page = next(doc.pages())
pix = page.get_pixmap(dpi=300, alpha=True)
img = pix.pil_image()
img.save(outfile+'_cr.png')

plt.show()
plt.close()



