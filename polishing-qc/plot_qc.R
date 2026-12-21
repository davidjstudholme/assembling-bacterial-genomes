args <- commandArgs(TRUE)
stopifnot(length(args)==1)
d <- args[1]
m <- read.delim(file.path(d,'stage_metrics.tsv'), colClasses=c(sample='character'))
p <- read.delim(file.path(d,'pairwise_changes.tsv'), colClasses=c(sample='character'))
stages <- c('medaka_rd_1','medaka_rd_2','polypolish','pypolca')
labels <- c('Medaka 1','Medaka 2','Polypolish','Pypolca')
pdf(file.path(d,'polishing_qc.pdf'),width=9,height=6)
for(metric in c('ale','cds','mean_aa','proteins_lt100aa')) {
  baseline <- m[m$stage=='medaka_rd_2',c('sample',metric)]
  y <- m[[metric]]-baseline[[metric]][match(m$sample,baseline$sample)]
  plot(1:4,rep(0,4),type='n',ylim=range(c(y,0))+c(-1,1)*max(0.01,diff(range(y))*.03),xaxt='n',xlab='',ylab=paste('Change from Medaka 2:',metric)); axis(1,1:4,labels); abline(h=0,col='grey')
  for(s in unique(m$sample)) {i <- which(m$sample==s); lines(match(m$stage[i],stages),y[i],type='b',col=adjustcolor('steelblue',.55),pch=16)}
}
z <- p[p$before=='medaka_rd_2' & p$after=='pypolca',]
barplot(z$ale_delta,names.arg=z$sample,las=2,ylab='ALE change',main='Net short-read polishing')
dev.off()
