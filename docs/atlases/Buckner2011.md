# Buckner2011: resting-state networks of the cerebellum

Buckner et al. (2011) assigned each voxel of the cerebellum to the cerebral network, out of the 7
or the 17 networks of Yeo et al. (2011), with the most similar pattern of resting-state functional
connectivity, from the data of 1,000 participants. There are two parcellations, into 7 and into 17
networks, each with a map of the confidence of the assignment. The authors distribute them in the
MNI152 space of FSL; the Diedrichsen lab prepared versions aligned to its own templates. Several
TemplateFlow templates hold the atlas; each describes its copy in its own
`docs/atlases/Buckner2011.md`.

## Methods

The participants were 1,000 clinically normal, English-speaking young adults, scanned during
eyes-open rest on matched 3 T Siemens Tim Trio scanners and divided into a discovery and a
replication sample (mean age 21.3 years in both; 42.6% and 42.8% male). The functional images
(gradient-echo EPI, TR 3,000 ms, TE 30 ms, flip angle 85°, 3 mm voxels) covered the whole brain,
cerebellum included. The structural data were processed with FreeSurfer 4.5.0, and the cerebellum
was aligned across participants by nonlinear volumetric registration: "All cerebellar analyses were
performed in FreeSurfer nonlinear volumetric space", which the authors related to FSL's MNI152 space
"by running the nonlinear FSL MNI152 template through the FreeSurfer pipeline". Because fMRI signal
blurs across the boundary between the cerebellum and the cerebral cortex, the average signals of the
left and right cerebral cortex within 6 and 7 mm of the cerebellum were regressed from the
cerebellar signal. For each cerebellar voxel, the authors estimated its profile of connectivity to
1,175 cortical regions, and a winner-take-all algorithm assigned it to one cerebral network (Buckner
et al., 2011); the authors note that "the algorithm assumes that there is a single best network".

The confidence maps hold, for each voxel, the silhouette of its assignment (Buckner et al., 2011,
Fig. 10): how similar its connectivity profile is to those of its network, compared with the next
closest network. Silhouettes lie between -1 and 1; the larger, the more confident the assignment,
and a negative value means that the voxel is on average closer to the next closest network (Yeo et
al., 2011). Regions near network boundaries are less confident.

The authors distribute their maps through FreeSurfer
(https://surfer.nmr.mgh.harvard.edu/fswiki/CerebellumParcellation_Buckner2011), in its
`average/Buckner_JNeurophysiol11_MNI152` directory: for the 7 and for the 17 networks, a
parcellation with a "loose" cerebellar mask and one in which "the cerebellar mask is tighter", each
with its confidence map, a colour table for each number of networks, and the FSL MNI152 1 mm
template "interpolated and intensity normalized into a 256 x 256 x 256 1mm-isotropic volume
(obtained by putting the FSL MNI152 1mm template through recon-all using FreeSurfer 4.5.0)", the
grid of the maps. The README does not say how the two masks were drawn. In the copy of FreeSurfer
7.2.0, the loose masks label 227,696 voxels and the tight masks 185,410; the confidence maps of the
tight masks cover exactly their labelled voxels, and those of the loose masks extend 39,450 voxels
beyond them. The paper reports that early visual (networks 1 and 2 of the 17) and auditory (network
14) networks have "no detectable representation in the cerebellum"; the 17-network parcellations
nevertheless give them a few voxels (734, 2,198 and 253 with the loose mask; 26, 936 and 163 with
the tight mask).

The Diedrichsen lab shares versions of the two parcellations and their confidence maps aligned to
SUIT and to its cerebellar-only version of MNI152NLin6Asym (its 7-network confidence map for
MNI152NLin6Asym is byte for byte the SUIT one), in its GitHub repository
(https://github.com/DiedrichsenLab/cerebellar_atlases, directory `Buckner_2011/`). Each template
that holds the atlas says which version it holds and how it was made.

## Evaluation

The parcellations of the discovery and replication samples, of 500 participants each, were "highly
similar" (Buckner et al., 2011, Fig. 7). "Complete topographic maps that captured much of the
topography of the 7-network parcellation could be produced with as few as 10 subjects. Details of
the 17-network parcellation, borders between regions, and the edge of the cerebellum near to the
cerebral cortex required much larger sample sizes to stabilize." Before mapping the whole
cerebellum, the authors compared the connectivity of the foot, hand and tongue representations of
the cerebral motor cortex, in all 1,000 participants, with the activation of 26 participants who
moved their foot, hand or tongue. The connectivity maps "revealed the expected inverted topography
in the contralateral cerebellum", were "generally more specific than the task-based activation
maps", and showed both the anterior and the posterior lobe representations, which the task data did
not; the authors add that "these differences are likely a function of statistical power".

## References

- Buckner RL, Krienen FM, Castellanos A, Diaz JC, Yeo BTT (2011). The organization of the human
  cerebellum estimated by intrinsic functional connectivity. J Neurophysiol 106(5):2322-2345.
  https://doi.org/10.1152/jn.00339.2011
- Yeo BTT, Krienen FM, Sepulcre J, Sabuncu MR, Lashkari D, Hollinshead M, Roffman JL, Smoller JW,
  Zöllei L, Polimeni JR, Fischl B, Liu H, Buckner RL (2011). The organization of the human cerebral
  cortex estimated by intrinsic functional connectivity. J Neurophysiol 106(3):1125-1165.
  https://doi.org/10.1152/jn.00338.2011
