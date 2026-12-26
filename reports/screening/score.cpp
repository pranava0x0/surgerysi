#include <cmath>
#include <string>
#include <iostream>
#include <vector>
#include "llama.h"
using namespace std;

// Input is decimal byte length followed by newline, then raw UTF-8. No server.
int main(int argc, char **argv){
 if(argc!=2) return 2;
 llama_backend_init();
 auto mp=llama_model_default_params();
 mp.n_gpu_layers=99;
 auto model=llama_model_load_from_file(argv[1],mp);
 if(!model) return 3;
 auto vocab=llama_model_get_vocab(model);
 auto templ=llama_model_chat_template(model,nullptr);
 if(!templ) return 4;
 string s(templ);
 cout<<s.size()<<"\n"<<s<<flush;
 auto cp=llama_context_default_params();
 cp.n_ctx=1024; cp.n_batch=512; cp.n_ubatch=512;
 auto ctx=llama_init_from_model(model,cp);
 if(!ctx)return 5;
 auto tokenize=[&](string text,bool special){
  vector<llama_token> ids(text.size()+16);
  int n=llama_tokenize(vocab,text.c_str(),text.size(),ids.data(),ids.size(),false,special);
  if(n<=0) exit(6);
  ids.resize(n);return ids;
 };
 vector<llama_token> candidates;
 for(char c:string("ABCD")){
  auto ids=tokenize(string(1,c),false);
  if(ids.size()!=1) return 7;
  candidates.push_back(ids[0]);
 }
 int n, choices;
 while(cin>>n>>choices){ if(choices<3 || choices>4)return 12;
  cin.get(); string text(n,'\0'); cin.read(&text[0],n);
  auto seq=tokenize(text,true);
  if(seq.size()>512)return 8;
  llama_memory_clear(llama_get_memory(ctx),false);
  if(llama_decode(ctx,llama_batch_get_one(seq.data(),seq.size())))return 9;
  float *logits=llama_get_logits_ith(ctx,-1);
  if(!logits)return 10;
  float best=-INFINITY;int answer=-1;
  for(int k=0;k<choices;++k){
   float score=logits[candidates[k]];
   if(!isfinite(score))return 11;
   if(score>best){answer=k;best=score;}
  }
  cout<<answer<<" "<<seq.size()<<endl;
 }
 llama_free(ctx);llama_model_free(model);llama_backend_free();
}
