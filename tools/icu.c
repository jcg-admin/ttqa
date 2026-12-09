#include <unicode/uspoof.h>
#include <unicode/uloc.h>
#include <stdio.h>
#include <assert.h>
#include <string.h>
int main(void){UErrorCode s=U_ZERO_ERROR; USpoofChecker *c=uspoof_open(&s); assert(U_SUCCESS(s)&&c); int32_t r=uspoof_areConfusableUTF8(c,"paypal",-1,"pаypal",-1,&s); assert(U_SUCCESS(s)&&r); printf("confusable=%d\n",r); char out[128]; int32_t n=uspoof_getSkeletonUTF8(c,0,"pаypal",-1,out,sizeof out,&s); assert(U_SUCCESS(s)&&n>0); printf("skeleton=%s\n",out); uspoof_close(c); uloc_forLanguageTag("es-MX",out,sizeof out,NULL,&s); assert(U_SUCCESS(s)&&!strcmp(out,"es_MX")); printf("locale=%s\n",out); char lang[32]; uloc_getLanguage(out,lang,sizeof lang,&s); assert(U_SUCCESS(s)&&!strcmp(lang,"es")); printf("language=%s\n",lang); return 0;}
