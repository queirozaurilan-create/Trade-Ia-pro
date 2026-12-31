#pragma once
#include <functional>
#include "mql5.h"
#include <map>
#include <set>
#include <dlfcn.h>
struct M1Bar{ long t; double o,h,l,c; long v; double sp=0; };   // sp: spread medio do minuto, quando o arquivo traz a 7a coluna
struct Sym{ std::string name; int digits=2; double point=0.01,contract=1,vmin=0.01,vmax=200,vstep=0.01,spread=0.2,commission=0,lev=500,swapL=0,swapS=0; long stops=0,freeze=0,fill=3; bool is24x7=true; double bid=0,ask=0; long lastTick=0; std::map<ENUM_TIMEFRAMES,std::vector<MqlRates>> bars; };
struct Pos{ ulong ticket=0; std::string sym; int dir=0; double vol=0,open=0,sl=0,tp=0,swap=0; long magic=0,t=0; std::string comment; };
struct Deal{ ulong ticket=0,pos=0; std::string sym; long t=0; int type=0,entry=0; double vol=0,price=0,profit=0,comm=0,swap=0; long magic=0; std::string comment; double spr=0,slip=0; };
struct Faults{ int requote=0,timeoutLost=0,timeoutDone=0,partial=0,dropSL=0,failModify=0,failClose=0,halfClose=0,placedClose=0; bool disconnected=false,noData=false,lagBars=false,noCalendar=false,noHist=false,noTicket=false; ulong badTicket=0,badProp=0; long usadas=0; int badSkip=0,badTimes=1<<30; double spreadMult=1,slippage=0,requoteMove=0; bool trocaRequote=false; int trocaFechar=0,trocaAbrir=0,trocas=0; long mexeFora=0; long abertasFora=0; std::string trocaPara="Demo-2"; };
struct Obj{ int type=0,z=0; long t1=0,t2=0; double p1=0,p2=0; std::map<int,long> i; std::map<int,std::string> s; };
struct Host{ bool cont=false;
  std::map<std::string,Sym> syms; std::vector<Pos> pos; std::vector<Deal> deals; Faults F; long now=0,localSkew=0,serverSkew=0,gmtOffset=0; ulong seq=1000; double balance=10000,money=1,maxDD=0; std::string currency="USD",dir="sandbox",server="Demo-1"; long login=123456;
  bool tester=true,optim=false,visual=false,netting=false,real=false,verbose=false,dealFlag=false; ulong avisado=0; int err=0,chart=0; long usec=1; long sends=0,opens=0,filled=0,mods=0,checks=0,stopOuts=0,badVolume=0,flushes=0,objCalls=0; std::map<uint,long> rets;
  std::map<std::string,std::pair<double,long>> gv; std::set<std::string> gvTemp; std::function<bool(char,const std::string&)> gvFail; std::vector<std::string> log,alerts; std::vector<std::pair<long,std::string>> news; std::map<int,std::map<std::string,Obj>> objs;
  std::function<void(const std::string&)> hook; std::function<void()> onOpen; std::function<void(const std::string&,double)> onSet; std::function<void(const std::string&)> onDel; double baseAntes=0; Sym& sym(const std::string&); void preload(const std::string&,const M1Bar&); void tick(const std::string&,double bid,long t,long vol); double ppl(const Pos&); double equity(); double margin(); void closePos(size_t,double,double,const char*); void checkStops(Sym&); void rollSwap(); void cash(double);
};
extern Host H; void resetIndicators(); double rnd(double,int);
struct EA{ void*h=nullptr; std::string sym,path; int chart=0; int(*init)()=nullptr; void(*deinit)(int)=nullptr; void(*tick)()=nullptr; void(*timer)()=nullptr; void(*deal)()=nullptr; void(*click)(const char*)=nullptr; double(*tester)()=nullptr; double(*get)(const char*)=nullptr; bool(*set)(const char*,const char*)=nullptr; int(*block)(int)=nullptr; const char*(*blockName)(int)=nullptr; int(*blockTotal)()=nullptr; const char*(*events)(int)=nullptr; const char*(*zonas)(const char*)=nullptr; int(*session)(long)=nullptr;long(*sesstart)(long)=nullptr; int(*rollover)(long)=nullptr; int(*weekend)(long)=nullptr; void(*dash)()=nullptr; std::vector<std::pair<std::string,std::string>> inputs; };
