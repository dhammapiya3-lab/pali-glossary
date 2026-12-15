// semi-global token alignment: A (nissaya, n) fully, B (vri, m) free ends.
#include <stdio.h>
#include <stdlib.h>
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); int n,m; fread(&n,4,1,f); fread(&m,4,1,f);
  int*A=malloc(4*n),*B=malloc(4*m); fread(A,4,n,f); fread(B,4,m,f); fclose(f);
  int MA=3,MI=-2,GA=-1,GB=-1; // GA: skip A token(nissaya extra), GB: skip B token(vri extra)
  unsigned char*T=malloc((size_t)(n+1)*(m+1));
  int*prev=calloc(m+1,4),*cur=calloc(m+1,4);
  for(int j=0;j<=m;j++){prev[j]=0;T[j]=0;}           // free start in B
  for(int i=1;i<=n;i++){
    cur[0]=prev[0]+GA; T[(size_t)i*(m+1)]=2;
    for(int j=1;j<=m;j++){
      int d=prev[j-1]+(A[i-1]==B[j-1]?MA:MI), u=prev[j]+GA, l=cur[j-1]+GB; int b=d,t=1;
      if(u>b){b=u;t=2;} if(l>b){b=l;t=3;}
      cur[j]=b; T[(size_t)i*(m+1)+j]=t;}
    int*x=prev;prev=cur;cur=x;}
  int bj=0,bv=prev[0]; for(int j=1;j<=m;j++) if(prev[j]>bv){bv=prev[j];bj=j;}   // free end in B
  // traceback: output for each A index the matched B index (-1 if gap)
  int*out=malloc(4*n); for(int i=0;i<n;i++)out[i]=-1;
  int i=n,j=bj;
  while(i>0&&j>0){unsigned char t=T[(size_t)i*(m+1)+j];
    if(t==1){out[i-1]=j-1;i--;j--;} else if(t==2){i--;} else if(t==3){j--;} else break;}
  FILE*g=fopen(argv[2],"wb"); fwrite(out,4,n,g); fclose(g);
  fprintf(stderr,"score %d end %d\n",bv,bj); return 0;}
