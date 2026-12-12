# HOCPA: the Harvard-Oxford cortical structural atlas

The Harvard-Oxford cortical structural atlas gives, for each voxel of the MNI152 space of FSL, the
probability that it belongs to each of 48 cortical structures. It was made from the segmentations
of 37 adults by the Harvard Center for Morphometric Analysis (CMA), and FSL distributes, at 1 mm and
2 mm, a 4D image of the 48 probability maps and three maximum-probability images, thresholded at 0,
25 and 50 %. Each structure covers both hemispheres: HOCPAL (`tf::docs/atlases/HOCPAL.md`)
separates the left and right parts, and HOSPA (`tf::docs/atlases/HOSPA.md`) is the subcortical
atlas that FSL describes with it. HOCPA is FSL's short name for the atlas, in its description file
`HarvardOxford-Cortical.xml`. Several TemplateFlow templates hold the atlas; each describes its copy
in its own `docs/atlases/HOCPA.md`.

The structures run from the frontal pole (label 1) to the occipital pole (label 48), in the order of
FSL's description file. Some gyri are divided into an anterior and a posterior division (superior
temporal gyrus, supramarginal gyrus, cingulate gyrus, parahippocampal gyrus, temporal fusiform
cortex), into an anterior division, a posterior division and a temporooccipital part (middle and
inferior temporal gyri), into a superior and an inferior division (lateral occipital cortex), or
into pars triangularis and pars opercularis (inferior frontal gyrus).

## Methods

FSL's documentation describes the cortical and subcortical atlases together: "Probabilistic atlases
covering 48 cortical and 21 subcortical structural areas, derived from structural data and
segmentations kindly provided by the Harvard Center for Morphometric Analysis." "T1-weighted images
of 21 healthy male and 16 healthy female subjects (ages 18-50) were individually segmented by the
CMA using semi-automated tools developed in-house. The T1-weighted images were affine-registered to
MNI152 space using FLIRT (FSL), and the transforms then applied to the individual labels. Finally,
these were combined across subjects to form population probability maps for each label." FSL thanks,
for the segmentations, David Kennedy and Christian Haselgrove (CMA), Bruce Fischl (Martinos Center
for Biomedical Imaging, MGH), Janis Breeze and Jean Frazier (Child and Adolescent Neuropsychiatric
Research Program, Cambridge Health Alliance), and Larry Seidman and Jill Goldstein (Department of
Psychiatry, Harvard Medical School).

FSL lists four references: Makris et al. (2006), Frazier et al. (2005), Desikan et al.
(2006) and Goldstein et al. (2007). Their abstracts report a study of the anterior and posterior
insula in 40 controls and 41 patients with schizophrenia, a study of limbic and thalamic volumes in
43 youths with bipolar disorder and 20 comparison subjects, an automated labelling of 34 cortical
regions per hemisphere validated on 40 scans, and a study of the hypothalamus in schizophrenia. They
do not mention the atlas, and no source says which of their participants, if any, are among the 37.

The probability maps hold whole percentages (up to 100 at 1 mm, 98 at 2 mm), on the grids of FSL's
MNI152 templates (182 x 218 x 182 voxels at 1 mm, 91 x 109 x 91 at 2 mm). In each voxel, the 48
probabilities add up to at most 100, except in 67 voxels of the 1 mm image, where they add up to 101
(rounding, most likely). In FSL's files, each maximum-probability image gives a voxel the structure
of highest probability where that probability is at least 0, 25 or 50 % (at 0 %, every voxel with a
probability above 0), and 0 elsewhere (measured on the 1 mm and 2 mm images). FSL warns that "the
index values in these xml files are equal to the volume number of the corresponding structure in the
4D prob atlases, but are one less than the number of the corresponding label in the maxprob
atlases": label 1 of the maximum-probability images is index 0 of the description file and the first
volume of the 4D image. At 50 %, the posterior division of the superior temporal gyrus (label 10)
keeps no voxel in the 1 mm image; it keeps 630 in the 2 mm image.

FSL's current files (its `data_atlases` repository, release 2103.0) and the Harvard-Oxford archive
that nilearn downloads from NITRC (which nilearn calls the "Harvard Oxford atlas packaged from FSL
5.0", https://www.nitrc.org/frs/download.php/9902/HarvardOxford.tgz) have the same voxels.

## References

- Desikan RS, Ségonne F, Fischl B, Quinn BT, Dickerson BC, Blacker D, Buckner RL, Dale AM,
  Maguire RP, Hyman BT, Albert MS, Killiany RJ (2006). An automated labeling system for
  subdividing the human cerebral cortex on MRI scans into gyral based regions of interest.
  NeuroImage 31(3):968-980. https://doi.org/10.1016/j.neuroimage.2006.01.021
- FSL (2021). data_atlases, release 2103.0: HarvardOxford.
  https://git.fmrib.ox.ac.uk/fsl/data_atlases/-/tree/2103.0/HarvardOxford
- FSL documentation. Standard templates and atlases: Harvard-Oxford cortical and subcortical
  structural atlases (retrieved 2026-12-05). https://fsl.fmrib.ox.ac.uk/fsl/docs/other/datasets.html
- Frazier JA, Chiu S, Breeze JL, Makris N, Lange N, Kennedy DN, Herbert MR, Bent EK, Koneru VK,
  Dieterich ME, Hodge SM, Rauch SL, Grant PE, Cohen BM, Seidman LJ, Caviness VS, Biederman J
  (2005). Structural brain magnetic resonance imaging of limbic and thalamic volumes in pediatric
  bipolar disorder. Am J Psychiatry 162(7):1256-1265. https://doi.org/10.1176/appi.ajp.162.7.1256
- Goldstein JM, Seidman LJ, Makris N, Ahern T, O'Brien LM, Caviness VS, Kennedy DN, Faraone SV,
  Tsuang MT (2007). Hypothalamic abnormalities in schizophrenia: sex effects and genetic
  vulnerability. Biol Psychiatry 61(8):935-945. https://doi.org/10.1016/j.biopsych.2006.06.027
- Makris N, Goldstein JM, Kennedy D, Hodge SM, Caviness VS, Faraone SV, Tsuang MT, Seidman LJ
  (2006). Decreased volume of left and total anterior insular lobule in schizophrenia. Schizophr
  Res 83(2-3):155-171. https://doi.org/10.1016/j.schres.2005.11.020
- nilearn (2026). nilearn/datasets/atlas.py, fetch_atlas_harvard_oxford, commit 4516388.
  https://github.com/nilearn/nilearn/blob/451638805d066ee8f509c6f3c5d5d87451e05c15/nilearn/datasets/atlas.py
