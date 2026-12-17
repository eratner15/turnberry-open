#include <algorithm>
extern "C" void calc(int n,int m,const float *r,const int *cards,float *out,float keep){
#pragma omp parallel for num_threads(4)
for(int c=0;c<m;c++){
 const int *a=cards+c*144; int totals[6]={};
 for(int i=0;i<144;i++) totals[i/24]+=a[i];
 for(int i=0;i<n;i++){
 const float *p=r+i*42;
 float cash=0;
 for(int j=0;j<6;j++,p+=7){
 if(!totals[j]) continue;
 float share=0,winners=0;int count=0;
 for(int k=0;k<=j%3;k++){
 int x=a[24*j+int(p[1+k])];float bet=p[4+k]+x;
 if(bet){count++;winners+=bet;if(x){cash+=x;share+=x/bet;}}
 }
 if(share)cash+=share*std::max(0.f,(p[0]+totals[j])*keep-winners)/count;
 }
 out[c*n+i]=cash*5;
 }
}
}
