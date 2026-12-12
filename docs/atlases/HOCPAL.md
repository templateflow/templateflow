# HOCPAL: the Harvard-Oxford cortical structural atlas, lateralized

The lateralized Harvard-Oxford cortical structural atlas divides each of the 48 cortical structures
of HOCPA (`tf::docs/atlases/HOCPA.md`) into a left and a right structure: 96 labels, odd for the
left hemisphere and even for the right, from the left frontal pole (label 1) to the right occipital
pole (label 96). Like HOCPA, it comes as a 4D image of the probability maps and three
maximum-probability images, thresholded at 0, 25 and 50 %, at 1 mm and 2 mm, in the MNI152 space of
FSL. Its description file, `HarvardOxford-Cortical-Lateralized.xml`, names it "Harvard-Oxford
Cortical Structural Atlas (Lateralized)", with the short name HOCPAL. Several TemplateFlow templates
hold the atlas; each describes its copy in its own `docs/atlases/HOCPAL.md`.

## Methods

No source describes how the lateralized atlas was made. FSL's documentation describes only the
cortical and subcortical atlases, from the segmentations of 37 adults by the Harvard Center for
Morphometric Analysis (see HOCPA for the participants, the method and the four references FSL lists:
Makris et al., 2006; Frazier et al., 2005; Desikan et al., 2006; Goldstein et al., 2007). FSL's
`data_atlases` repository holds no lateralized file at any of the tags checked (fsl-5_0_8,
fsl-5_0_9, fsl-5_0_11, FSL6-0-0, FSL6-0-1, cvsFINAL, 2006.0, and 2103.0, the release that current
FSL installs), and FSL's release notes, as captured in May 2016, do not mention it. The atlas is in
the Harvard-Oxford archive that nilearn downloads from NITRC
(https://www.nitrc.org/frs/download.php/9902/HarvardOxford.tgz), which nilearn calls the "Harvard
Oxford atlas packaged from FSL 5.0": files `HarvardOxford-cortl-prob-{1,2}mm.nii.gz`,
`HarvardOxford-cortl-maxprob-thr{0,25,50}-{1,2}mm.nii.gz` and the description file, all dated
2015-07-18 in the archive (its bilateral cortical images are dated 2007-08-07).

Measured on those files: in every voxel, the left and the right map of a structure add up to its map
in HOCPA, within one percentage point (rounding, most likely). The division does not follow the
midline: at 1 mm, the left maps reach 8 mm to the right of the midline (x = 8) and the right maps 6
mm to its left (x = -6). Most likely, therefore, the lateralized maps were made from the same
segmentations, with the left and right parts of each structure kept apart; no source says so.

The maximum-probability images follow the rule of HOCPA's: the structure of highest probability
where that probability is at least 0, 25 or 50 % (at 0 %, every voxel with a probability above 0),
and 0 elsewhere (measured on the 1 mm and 2 mm images). Label 1 is index 0 of the description file
and the first volume of the 4D image. At 50 %, the left and right posterior divisions of the
superior temporal gyrus (labels 19 and 20) and the left supracalcarine cortex (label 93) keep no
voxel in the 1 mm image, and the left and right supracalcarine cortex (labels 93 and 94) none in
the 2 mm image.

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
