### Get the raw sequence reads

fastq-dump --gzip --split-files SRR30016543 SRR30016544 SRR30016545 SRR30016546 SRR27397079 SRR29823100 SRR29823101 SRR29823102 SRR30018464 SRR30018465 SRR30018466 SRR29692752 SRR29692753 SRR29692754 SRR29692755 SRR29692756 SRR29692757 SRR29692758 SRR29692759 SRR29692760 SRR29692761 SRR29692762 SRR29694607 SRR29694608 SRR29694609 SRR15305410 SRR15305411 SRR15305412 SRR15305413 SRR15305414 SRR15305415 SRR15305416 SRR15305417 SRR15305418 SRR15305419 SRR15305420 SRR15305421 SRR15305422 SRR15305423 SRR15305424 SRR15305425 SRR15305426 SRR15305427 SRR15305428 SRR15305429 SRR15305430 SRR15305431 SRR15305432 SRR15305433 SRR15305434 SRR15305435

### Hybracter hybrid assembly

#conda create -n hybracter_env python=3.11
conda activate hybracter_env
#conda install -c conda-forge -c bioconda hybracter
hybracter install
conda list -n hybracter_env > hybracter_env_packages.txt
conda env export > hybracter_env.yaml

hybracter hybrid -i hybracter.csv -o hybracter-hybrid -t 12

# Filter/trim short reads for Unicycler assembly
trim_galore -q 30 --paired 	SRR29692762_1.fastq.gz	SRR29692762_2.fastq.gz
trim_galore -q 30 --paired 	SRR29823101_1.fastq.gz	SRR29823101_2.fastq.gz
trim_galore -q 30 --paired 	SRR29694609_1.fastq.gz	SRR29694609_2.fastq.gz
trim_galore -q 30 --paired 	SRR29694607_1.fastq.gz	SRR29694607_2.fastq.gz
trim_galore -q 30 --paired 	SRR29692760_1.fastq.gz	SRR29692760_2.fastq.gz
trim_galore -q 30 --paired 	SRR29823102_1.fastq.gz	SRR29823102_2.fastq.gz
trim_galore -q 30 --paired 	SRR29692761_1.fastq.gz	SRR29692761_2.fastq.gz
trim_galore -q 30 --paired 	SRR29823100_1.fastq.gz	SRR29823100_2.fastq.gz
trim_galore -q 30 --paired 	SRR29692755_1.fastq.gz	SRR29692755_2.fastq.gz

###  Unicycler short-read assembly

#conda create -n unicycler_env
conda activate unicycler_env
#conda install bioconda::unicycler

conda list -n unicycler_env > unicycler_env_packages.txt
conda env export > unicycler_env.yaml

unicycler -1 	SRR29692762_1_val_1.fq.gz	-2	SRR29692762_2_val_2.fq.gz	-o NCPPB_2058.unicycler
unicycler -1 	SRR29823101_1_val_1.fq.gz	-2	SRR29823101_2_val_2.fq.gz	-o NCPPB_2182.unicycler
unicycler -1 	SRR29694609_1_val_1.fq.gz	-2	SRR29694609_2_val_2.fq.gz	-o NCPPB_2228.unicycler
unicycler -1 	SRR29694607_1_val_1.fq.gz	-2	SRR29694607_2_val_2.fq.gz	-o NCPPB_2368.unicycler
unicycler -1 	SRR29692760_1_val_1.fq.gz	-2	SRR29692760_2_val_2.fq.gz	-o NCPPB_2832.unicycler
unicycler -1 	SRR29823102_1_val_1.fq.gz	-2	SRR29823102_2_val_2.fq.gz	-o NCPPB_4347.unicycler
unicycler -1 	SRR29692761_1_val_1.fq.gz	-2	SRR29692761_2_val_2.fq.gz	-o NCPPB_481.unicycler
unicycler -1 	SRR29823100_1_val_1.fq.gz	-2	SRR29823100_2_val_2.fq.gz	-o NCPPB_570.unicycler
unicycler -1 	SRR29692755_1_val_1.fq.gz	-2	SRR29692755_2_val_2.fq.gz	-o NCPPB_993.unicycler
