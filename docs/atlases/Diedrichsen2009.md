# Diedrichsen2009: probabilistic atlas of the cerebellar lobules and nuclei

The probabilistic atlas of the human cerebellum (Diedrichsen et al., 2009) gives, for each voxel,
the probability that it belongs to each of 28 lobular compartments, and, from Diedrichsen et al.
(2011), to each of the deep cerebellar nuclei, with a maximum-probability map of the 34 labels.
The compartments (labels 1 to 28 in the lab's current files) are lobules I to IV (as one), V, VI,
Crus I, Crus II, VIIb, VIIIa, VIIIb, IX and X, each divided into left and right hemisphere and, for
lobules VI to X, the vermis. The nuclei (labels 29 to 34) are the dentate, interposed and fastigial
nuclei of each side. The authors made versions of the atlas for several normalization methods, in
SUIT space and in MNI152 space. Several TemplateFlow templates hold the atlas; each describes its
copy in its own `docs/atlases/Diedrichsen2009.md`.

## Methods

Lobules: 20 healthy right-handed adults (10 men, 10 women, aged 19 to 27, mean 23.7), none of them
among the participants of SUIT, had a T1-weighted MPRAGE scan with 1 mm voxels: ten on a 3 T
Siemens Trio at Royal Holloway University of London, ten on a 3 T Philips Intera at Johns Hopkins
Medical School. After isolating the cerebellum with the SUIT toolbox, the authors
identified the cerebellar fissures on each scan, using the atlas of one individual by Schmahmann
et al. (2000) as reference, and drew a mask of each lobule over the T1-weighted images in FSLview,
refining them until the authors agreed. The vermis was defined only for lobules VI to X, as the
anterior lobe has no clear boundary between vermis and hemispheres; the anterior lobe was divided
at the midline (Diedrichsen et al., 2009).

The scans were normalized with six methods: (1) affine registration to the standard MNI152
template, without skull stripping, with SPM5; (2) affine registration of the skull-stripped scans
to the 2 mm brain-only nonlinear MNI152 template, with FLIRT; (3) the standard nonlinear
normalization of SPM2 and SPM5 to the MNI152 template; (4) the simultaneous segmentation and
normalization of SPM5; (5) FNIRT, to the nonlinear MNI152 template; and (6) the nonlinear
normalization to SUIT (Diedrichsen, 2006) with the toolbox's defaults under SPM5. Each mask was
resliced with the transform of its scan (trilinear interpolation) and the masks were averaged
across participants into probability maps. The maximum-probability map gives each voxel the
compartment of highest probability, and 0 where that probability is below 0.25.

The paper discusses which versions the authors publish. One is for the nonlinear normalization of
SPM2 and SPM5, "because we think it will prove useful for the interpretation of existing imaging
studies", although that method gives "a mean cerebellum that is systematically elongated in the
z-direction by approximately 1 cm" and the authors "would discourage the use of this normalization
method" for new studies. "FNIRT and segmentation and normalization in SPM5 led to similar results
and we therefore provide only one version of the atlas for these two method. A separate atlas is
published for the SUIT method, which resulted in the best overlap after normalization." The paper
adds that "Various versions of the atlas based on different normalization methods and image analysis
packages are available" on the lab's page. The lab's current page
(https://www.diedrichsenlab.org/imaging/propatlas.htm) lists versions for FLIRT, FNIRT, the
segmentation and normalization of SPM5 and SPM12 ("MNISegment"), SUIT and the nonlinear
normalization of SPM2 and SPM5, and states that "The FLIRT and FNIRT versions are already included
in current distributions of FSL". The lab's GitHub repository
(https://github.com/DiedrichsenLab/cerebellar_atlases, directory `Diedrichsen_2009/`) holds the
atlas in SUIT space and on the lab's cerebellar-only versions of MNI152NLin6Asym and
MNI152NLin2009cSym. Each template that holds the atlas says which version it holds.

Nuclei: Diedrichsen et al. (2011) scanned 28 healthy participants and kept 23 (9 men, 14 women,
aged 21 to 61, mean 35.1), with susceptibility-weighted imaging at 7 T (0.5 mm voxels) and a 1 mm
T1-weighted MPRAGE. The nuclei were drawn by hand on the filtered phase images and refined on the
susceptibility-weighted images; the emboliform and globose nuclei were combined as the interposed
nucleus. The drawings were smoothed (1.5 mm FWHM) and binarized without changing their extent,
normalized (among other methods, to SUIT) and averaged into probability maps, which the authors
integrated into the lobular atlas. For their map of the most likely nucleus, they thresholded each
probability map so that the extent of the nucleus matched its average extent in individuals.

## Evaluation

As a measure of overlap, the authors averaged over the cerebellar voxels the probability of the
most probable compartment. It was 75% after normalization to SUIT, against 49% for affine
registration without skull stripping, 57% for the standard nonlinear normalization of SPM5, 61%
for affine registration after skull stripping (FLIRT), 67% for the segmentation and normalization
of SPM5, and 68% for FNIRT (Diedrichsen et al., 2009). FLIRT, FNIRT, the segmentation of SPM5 and
SUIT placed the cerebellum in good spatial correspondence; SUIT and FNIRT agreed best, with "only
1.75% of the voxels in the cerebellar volume assigned to different compartments". For the nuclei,
the existing normalization methods did not give an overlap good enough to study functional
specialization within them; Diedrichsen et al. (2011) proposed a normalization to SUIT that also
aligns the dentate nucleus as seen on T2*-weighted or susceptibility-weighted images.

## References

- Diedrichsen J (2006). A spatially unbiased atlas template of the human cerebellum. NeuroImage
  33(1):127-138. https://doi.org/10.1016/j.neuroimage.2006.05.056
- Diedrichsen J, Balsters JH, Flavell J, Cussans E, Ramnani N (2009). A probabilistic MR atlas of
  the human cerebellum. NeuroImage 46(1):39-46. https://doi.org/10.1016/j.neuroimage.2009.01.045
- Diedrichsen J, Maderwald S, Küper M, Thürling M, Rabe K, Gizewski ER, Ladd ME, Timmann D (2011).
  Imaging the deep cerebellar nuclei: A probabilistic atlas and normalization procedure.
  NeuroImage 54(3):1786-1794. https://doi.org/10.1016/j.neuroimage.2010.10.035
- Schmahmann JD, Doyon J, Toga A, Petrides M, Evans A (2000). MRI Atlas of the Human Cerebellum.
  Academic Press, San Diego.
