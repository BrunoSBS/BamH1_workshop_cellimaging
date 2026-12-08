well_features.csv / well_features.parquet
One row per WELL (mean over all cells in that well, across all its sites),
pooled across 33 plates.

Pipeline:
  1. Per-cell features extracted from CellProfiler Nuclei/Cells/Cytoplasm
     tables (F:\BamH1).
  2. Each cell's features z-scored against its OWN PLATE's 'DMSO'
     control cells (mean/std pooled from that plate's DMSO cells).
  3. All cells within a well averaged (mean) -> one vector per well.
  4. Correlation-pruned (threshold 0.95, decided on the
     train split only): 2476 -> 850 features.

Compound/concentration/moa come from the curated metadata file
(BBBC021_moa_ge4_compounds_with_DMSO.csv), joined on (plate, well).

Split: assigned by COMPOUND, not randomly -- for each MoA, 2 of its 4
compounds -> train, 1 -> test, 1 -> validation (see mapping below).
DMSO wells are split 50%/25%/
25% (train/test/validation) since
DMSO isn't a held-out "drug" but still needs representation in every split.

Compound -> split assignment:
  DNA damage: chlorambucil->train, cisplatin->train, etoposide->test, mitomycin C->validation
  DNA replication: camptothecin->train, floxuridine->train, methotrexate->test, mitoxantrone->validation
  Microtubule destabilizers: colchicine->train, demecolcine->train, nocodazole->test, vincristine->validation
  Protein degradation: ALLN->train, MG-132->train, lactacystin->test, proteasome inhibitor I->validation

To get X / Y for training:
  X = df[feature_columns]      (see feature_columns.txt, 850 columns)
  Y = df[["moa"]]  (5 classes: the 4 MoAs + DMSO)
  train = df[df.split == "train"]; test = df[df.split == "test"]; val = df[df.split == "validation"]

  moa is left as a raw string: fit sklearn's LabelEncoder on train["moa"]
  only, then .transform() test/val["moa"] with it.

Columns:
  plate, well, n_cells
      identifiers; n_cells = how many segmented cells were averaged into
      this well's vector.
  compound, concentration, moa
      treatment applied to the well.
  split
      "train" / "test" / "validation", assigned by compound (see above).
  850 feature columns (see feature_columns.txt) = X
      numeric CellProfiler morphology/intensity/texture features, prefixed
      Nuclei_/Cells_/Cytoplasm_. Per-plate z-scored against DMSO controls,
      correlation-pruned, averaged per well.

Split sizes (wells): train=147, test=70, validation=95
MoA counts:
moa
DMSO                         198
Microtubule destabilizers     42
DNA damage                    27
DNA replication               24
Protein degradation           21

well_features_pca.csv / well_features_pca.parquet
Same rows and id/label/split columns, but the 850 feature columns
are replaced by 50 principal components (PC1..PC50),
fit by PCA on the train split's pruned features and applied to all rows.
Together they explain 98.8% of the train split's variance.
See pca_scree.png for per-component variance.

pca_scree_nuclei.png / pca_scree_cells.png / pca_scree_cytoplasm.png
Same idea as pca_scree.png, but PCA fit separately on each object type's
own pruned feature subset (not used to build any output table, just to
compare how much variance each feature type carries on its own).

correlation_heatmap.png
Pearson correlation matrix of all 2476 features (before
correlation pruning), computed on the train split. Axes are feature index
(not labeled individually -- too many to show), color is correlation
(-1 to 1). Visual check of how much redundancy --corr_threshold removed.
