# BamH1\_workshop\_cellimaging

scrathcpad and other info: https://docs.google.com/document/d/1M\_KZ5q-V83M\_l7SjU36PYRZrx\_mipG1LwCi4PXJ8snA/edit?tab=t.0



I wonder if you could build a null model to test this ability to find hierarchy? For example, simulate sequences from a ground truth with non-hierarchical states but similar non-Markovian statistics, then apply your same pipeline to see if it still produces hierarchical clusters (artifact of the method) or not (finding true hierarchy in the data)?



Is the distribution of transitions stationary? I would expect slowly varying internal states, such as hunger or time of day, to change the transition probabilities, which could make the dynamics look non-Markovian even after accounting for long-term history.



In zebrafish, is there an established skeleton or set of keypoints to track for the behaviors you're interested in, or do you have to identify them yourself?

Will your fish grow in size during this developmental period you are tracking?

