# Schaefer2018: local-global parcellations of the cerebral cortex

Schaefer et al. (2018) parcellated the cerebral cortex from the resting-state fMRI of 1,489 young
adults with a gradient-weighted Markov random field (gwMRF) model, which combines the local
gradients and the global similarity of functional connectivity. The authors' repository (CBIG)
holds parcellations of 100 to 1000 parcels, in steps of 100, in three versions that "have the same
ROIs just with different ROI name and different ROI orderrings": parcels matched to the 7 or to the
17 networks of Yeo et al. (2011), and parcels matched to the 17 networks of Kong et al. (2021), a
version CBIG calls Kong2022. The parcellations were computed on fsaverage6, and CBIG distributes
them on fsaverage, fsaverage5 and fsaverage6, on fsLR (32k) and in the MNI152 space of FSL (1 mm
and 2 mm). Several TemplateFlow templates hold the atlas; each describes its copy in its own
`docs/atlases/Schaefer2018.md`.

## Methods

The data are those of 1,489 participants (ages 18 to 35) of the Brain Genomics Superstruct Project
(GSP; Holmes et al., 2015), scanned on matched 3 T Siemens Tim Trio scanners at Harvard University
and Massachusetts General Hospital with a 12-channel head coil: one or two resting-state runs each
(1,083 participants had two), of 6 min 12 s, with 3 mm voxels and a TR of 3.0 s, and one structural
scan with 1.2 mm voxels. The structural scans were processed with FreeSurfer 4.5.0. The functional
preprocessing included slice-timing and motion correction, low-pass filtering below 0.08 Hz, and
the regression of the motion parameters, of the ventricular, white-matter and whole-brain signals
and of a linear trend; the data were projected onto fsaverage6 (vertices about 2 mm apart) and
smoothed with a 6 mm FWHM kernel (Schaefer et al., 2018).

The gwMRF objective has three terms (Schaefer et al., 2018). A global similarity term, the analog
of the von Mises-Fisher mixture model of Yeo et al. (2011), encourages locations with similar fMRI
time courses to share a parcel. A pairwise term penalizes neighbouring locations with different
labels, less and less as the local gradient of resting-state functional connectivity between them
grows, with the gradients of Gordon et al. (2016). A third term "encourages brain locations
constituting a parcel to not be too far from the parcel center", so that parcels are spatially
connected. The objective was optimized for each hemisphere with graph cuts, starting with a strong
weight on the third term and decreasing it, because "an overly strong third term would result in
extremely round parcels, which are not biologically plausible"; the authors "find that the third
term is driven to zero for almost all parcels in practice".

The paper describes parcellations of 400, 600, 800 and 1000 parcels computed from all 1,489
participants; a split into a training half (744) and a test half (745) served the evaluation below.
CBIG's README describes the released series as computed from the same data with the same
approach, with "cortical parcels ranging from 100 to 1000 parcels"; its release notes add the
parcellations of 300 and 500 parcels in release v0.6.3 (2018-07-17) and those of 700 and 900 in
v0.10.2 (2019-05-23). According to CBIG's READMEs, the parcellations "were first computed in
Freesurfer `fsaverage6` space and sampled to `fsaverage5` and `fsaverage` space" and "were also
projected to HCP `fslr32k` and FSL `MNI` space", and the MNI152 files are aligned with FSL's 1 mm
and 2 mm MNI152 templates. The READMEs do not say how the parcellations were projected.

In the paper, each parcel was coloured "based on its spatial overlap with the original 7-network and
17-network parcellations" of Yeo et al. (2011). In CBIG's 7- and 17-network versions, each parcel is
named after the network it matches and after one of the "Yeo2011 split components", the spatially
contiguous components of that network: in `17Networks_LH_DefaultA_pCunPCC_1`, the number of
networks, the hemisphere, the network, the component and a number (CBIG's
`Updates/Update_20190916_README.md`). The 7 networks are Vis, SomMot, DorsAttn, SalVentAttn, Limbic,
Cont and Default; the 17 are VisCent, VisPeri, SomMotA and B, DorsAttnA and B, SalVentAttnA and B,
LimbicA and B, ContA to C, DefaultA to C and TempPar. In the Kong2022 version, "the Schaefer ROIs
were matched with individual-specific 17-network parcellations from HCP subjects. After obatining
the network assignment for each HCP subject, we summed the network assignment matrices across all
subjects and assigned each ROI to the network with most subjects. The ROI names were manually
named." (CBIG's README); its networks are DefaultA to C, Language, ContA to C, SalVenAttnA and B,
DorsAttnA and B, Aud, SomMotA and B, and VisualA to C. CBIG gives the reason for the name: "This
version is named as Kong2022 instead of Kong2021 is because the paper was published earlier than we
expected." In CBIG's lookup tables, the parcels of the left hemisphere come first, grouped by
network, then those of the right; in the 7-network tables of 800 and 1000 parcels, the last one and
two right Cont parcels follow the right Default ones.

CBIG has changed the files since the paper. In release v0.14.3 (2019-09-16), it wrote that "some of
the Schaefer parcels have the wrong label names, although the parcel boundaries are correct",
because of "a bug in the algorithm that matches the Schaefer parcellations with the Yeo2011 split
components". It renamed the parcels with a new matching algorithm, distinguished Limbic A and B in
the names of the 17-network versions, and reordered the parcels of the versions in which a network
name changed (17 networks with 500 to 1000 parcels, and 7 networks with 900); its file
`Update_20190916_index_changes.mat` maps the old order to the new. Release v0.20.0 (2021-05-31)
added the Kong2022 version. After their data fixes of December 2026,
the TemplateFlow templates that hold the atlas follow CBIG's files at commit 634f676 (2026-10-01;
the folder of the parcellations last changed on 2025-02-21).

## Evaluation

The authors compared gwMRF parcellations computed from the training half (744 participants), each
with as many parcels as the parcellation it was compared with, to four published parcellations:
those of Craddock et al. (2012), Shen et al. (2013), Gordon et al. (2016) and Glasser et al.
(2016). In task fMRI of the Human Connectome Project (HCP; 745 participants), the gwMRF parcels were
more homogeneous than all four, with average improvements of 4.7% over Gordon's, 2.7% over
Craddock's, 2.3% over Shen's and 0.8% over Glasser's. In resting-state fMRI of the GSP test half
(745, on fsaverage), of the HCP (820, on fsLR) and of 205 participants aged 6 to 85 of the NKI
Rockland Sample (in MNI152 space), their connectivity was more homogeneous, with average
improvements of 8.0% over Gordon's, 4.6% over Craddock's, 4.5% over Shen's and 7.7% over
Glasser's. Their boundaries agreed with those of 10 architectonic areas as well as Gordon's, better
than Craddock's and Shen's, and worse than Glasser's, and with those of 18 visuotopic areas better
than Gordon's, as well as Craddock's and Shen's, and worse than Glasser's (uncorrected tests). The
authors note that the Glasser parcellation was drawn semi-automatically, by an anatomist selecting
multimodal gradients, and partly from the same HCP data. Parcellations of 400, 600, 800 and 1000
parcels computed separately from the two halves assigned 81%, 76%, 75% and 69% of the vertices to
the same parcels. Clustered into 7 and 17 networks, the 400-parcel parcellation of all participants
gave networks "visually very similar to the original networks" of Yeo et al. (2011).

The authors warn that "Projecting a parcellation to a coordinate system different from where it
was derived can significantly deteriorate the parcellation quality": compared on fsaverage, their
parcellations were 7.6% and 7.2% more homogeneous than those of Shen and Craddock, which were
derived in MNI152 space; compared in MNI152 space, 1.0% and 1.8% (Schaefer et al., 2018).

## References

- Computational Brain Imaging Group (CBIG) (2026). Schaefer2018_LocalGlobal: README.md,
  Parcellations/MNI/README.md and Parcellations/Updates/Update_20190916_README.md,
  ThomasYeoLab/CBIG at commit 634f676.
  https://github.com/ThomasYeoLab/CBIG/tree/634f676630929a71297852d01dd92a287103e861/stable_projects/brain_parcellation/Schaefer2018_LocalGlobal
- Craddock RC, James GA, Holtzheimer PE, Hu XP, Mayberg HS (2012). A whole brain fMRI atlas
  generated via spatially constrained spectral clustering. Hum Brain Mapp 33(8):1914-1928.
  https://doi.org/10.1002/hbm.21333
- Glasser MF, Coalson TS, Robinson EC, Hacker CD, Harwell J, Yacoub E, Ugurbil K, Andersson J,
  Beckmann CF, Jenkinson M, Smith SM, Van Essen DC (2016). A multi-modal parcellation of human
  cerebral cortex. Nature 536(7615):171-178. https://doi.org/10.1038/nature18933
- Gordon EM, Laumann TO, Adeyemo B, Huckins JF, Kelley WM, Petersen SE (2016). Generation and
  evaluation of a cortical area parcellation from resting-state correlations. Cereb Cortex
  26(1):288-303. https://doi.org/10.1093/cercor/bhu239
- Holmes AJ, Hollinshead MO, O'Keefe TM, Petrov VI, Fariello GR, Wald LL, Fischl B, Rosen BR,
  Mair RW, Roffman JL, Smoller JW, Buckner RL (2015). Brain Genomics Superstruct Project initial
  data release with structural, functional, and behavioral measures. Sci Data 2:150031.
  https://doi.org/10.1038/sdata.2015.31
- Kong R, Yang Q, Gordon E, Xue A, Yan X, Orban C, Zuo XN, Spreng N, Ge T, Holmes A, Eickhoff S,
  Yeo BTT (2021). Individual-specific areal-level parcellations improve functional connectivity
  prediction of behavior. Cereb Cortex 31(10):4477-4500. https://doi.org/10.1093/cercor/bhab101
- Schaefer A, Kong R, Gordon EM, Laumann TO, Zuo XN, Holmes AJ, Eickhoff SB, Yeo BTT (2018).
  Local-global parcellation of the human cerebral cortex from intrinsic functional connectivity
  MRI. Cereb Cortex 28(9):3095-3114. https://doi.org/10.1093/cercor/bhx179
- Shen X, Tokoglu F, Papademetris X, Constable RT (2013). Groupwise whole-brain parcellation from
  resting-state fMRI data for network node identification. NeuroImage 82:403-415.
  https://doi.org/10.1016/j.neuroimage.2013.05.081
- Yeo BTT, Krienen FM, Sepulcre J, Sabuncu MR, Lashkari D, Hollinshead M, Roffman JL, Smoller JW,
  Zöllei L, Polimeni JR, Fischl B, Liu H, Buckner RL (2011). The organization of the human cerebral
  cortex estimated by intrinsic functional connectivity. J Neurophysiol 106(3):1125-1165.
  https://doi.org/10.1152/jn.00338.2011
