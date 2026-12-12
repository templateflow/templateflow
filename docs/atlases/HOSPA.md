# HOSPA: the Harvard-Oxford subcortical structural atlas

The Harvard-Oxford subcortical structural atlas gives, for each voxel of the MNI152 space of FSL,
the probability that it belongs to each of 21 structures: the cerebral white matter, cerebral
cortex, lateral ventricle, thalamus, caudate, putamen, pallidum, hippocampus, amygdala and accumbens
of each hemisphere, and the brainstem. Labels 1 to 7 are the left cerebral white matter to the left
pallidum, label 8 the brainstem, labels 9 to 11 the left hippocampus, amygdala and accumbens, and
labels 12 to 21 the right cerebral white matter to the right accumbens, in the same order. It was
made from the segmentations of 37 adults by the Harvard Center for Morphometric Analysis (CMA), and
FSL distributes, at 1 mm and 2 mm, a 4D image of the 21 probability maps and three
maximum-probability images, thresholded at 0, 25 and 50 %. HOCPA (`tf::docs/atlases/HOCPA.md`) is
the cortical atlas that FSL describes with it. HOSPA is FSL's short name for the atlas, in its
description file `HarvardOxford-Subcortical.xml`. Several TemplateFlow templates hold the atlas;
each describes its copy in its own `docs/atlases/HOSPA.md`.

## Methods

FSL's documentation describes the cortical and subcortical atlases together: "Probabilistic atlases
covering 48 cortical and 21 subcortical structural areas, derived from structural data and
segmentations kindly provided by the Harvard Center for Morphometric Analysis." "T1-weighted images
of 21 healthy male and 16 healthy female subjects (ages 18-50) were individually segmented by the
CMA using semi-automated tools developed in-house. The T1-weighted images were affine-registered to
MNI152 space using FLIRT (FSL), and the transforms then applied to the individual labels. Finally,
these were combined across subjects to form population probability maps for each label." HOCPA lists
the people FSL thanks for the segmentations and the four references FSL lists (Makris et al., 2006;
Frazier et al., 2005; Desikan et al., 2006; Goldstein et al., 2007).

The probability maps hold percentages from 0 to 100, stored as floating-point numbers, on the grids
of FSL's MNI152 templates (182 x 218 x 182 voxels at 1 mm, 91 x 109 x 91 at 2 mm). In each voxel,
the 21 probabilities add up to at most 100 % (measured). Each maximum-probability image gives a
voxel the structure of highest probability where that probability is at least 0, 25 or 50 % (at
0 %, every voxel with a probability above 0), and 0 elsewhere (measured on the 1 mm and 2 mm
images); all 21 structures keep voxels at every threshold. FSL warns that "the index values in these
xml files are equal to the volume number of the corresponding structure in the 4D prob atlases, but
are one less than the number of the corresponding label in the maxprob atlases": label 1 is index 0
of the description file and the first volume of the 4D image.

FSL's folder of the atlas also holds a list, `labels`, of 21 numbers, one per structure in the order
of the description file, and a script, `relabel`, that renumbers a maximum-probability image with
them. The numbers are those of the same structures in FreeSurfer's colour table
(`FreeSurferColorLUT.txt`), from 2 (Left-Cerebral-White-Matter) to 58 (Right-Accumbens-area).

FSL's current files (its `data_atlases` repository, release 2103.0) and the Harvard-Oxford archive
that nilearn downloads from NITRC (which nilearn calls the "Harvard Oxford atlas packaged from FSL
5.0", https://www.nitrc.org/frs/download.php/9902/HarvardOxford.tgz) have the same voxels. Their
description files differ in one name: label 3 is "Left Lateral Ventrical" in the archive's file and
"Left Lateral Ventricle" in release 2103.0. In the archive, the subcortical images and description
file are dated 2013-02-06, and the cortical images 2007-08-07. FSL's release notes list a
"Harvard-Oxford subcortical atlas fix" in FSL 5.0.2.2 (2013-02-15), without details; most likely,
the subcortical files of the archive are those of the fix, but no source says so.

## References

- Desikan RS, Ségonne F, Fischl B, Quinn BT, Dickerson BC, Blacker D, Buckner RL, Dale AM,
  Maguire RP, Hyman BT, Albert MS, Killiany RJ (2006). An automated labeling system for
  subdividing the human cerebral cortex on MRI scans into gyral based regions of interest.
  NeuroImage 31(3):968-980. https://doi.org/10.1016/j.neuroimage.2006.01.021
- FSL (2015). WhatsNew, FslWiki (last edited 2015-09-29), captured by the Internet Archive on
  2016-05-28.
  https://web.archive.org/web/20160528020111/http://fsl.fmrib.ox.ac.uk:80/fsl/fslwiki/WhatsNew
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
