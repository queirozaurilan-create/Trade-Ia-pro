//+------------------------------------------------------------------+
//| StateStore.mqh - persistencia local chave=valor com checksum     |
//| Grava em arquivo temporario e depois renomeia, para que uma      |
//| queda de energia nunca deixe o arquivo pela metade.              |
//+------------------------------------------------------------------+
#ifndef SSG_STATE_MQH
#define SSG_STATE_MQH
#include "Signals.mqh"

class CStateStore
  {
private:
   string            m_file;
   string            m_k[];
   string            m_v[];
   int               m_n;

   long              Checksum() const
     {
      long c=7;
      for(int i=0;i<m_n;i++)
        {
         string s=m_k[i]+"="+m_v[i];
         int len=StringLen(s);
         for(int j=0;j<len;j++) c=(c*31+StringGetCharacter(s,j))%1000000007;
        }
      return c;
     }
   bool              ReadFile(const string name)
     {
      m_n=0;
      int h=FileOpen(name,FILE_READ|FILE_TXT|FILE_ANSI,0,CP_UTF8);
      if(h==INVALID_HANDLE) return false;
      long sum=-1;
      while(!FileIsEnding(h))
        {
         string line=FileReadString(h);
         StringTrimRight(line);
         int p=StringFind(line,"=");
         if(p<=0) continue;
         string k=StringSubstr(line,0,p),v=StringSubstr(line,p+1);
         if(k=="checksum") sum=StringToInteger(v); else Put(k,v);
        }
      FileClose(h);
      return (m_n>0 && sum==Checksum());
     }

public:
                     CStateStore():m_file(""),m_n(0) {}
   void              Init(const string file) { m_file=file; m_n=0; }
   void              Rename(const string file) { m_file=file; }      // o que foi lido continua valendo; a proxima gravacao vai para o novo nome
   void              Clear() { m_n=0; }
   void              Put(const string k,const string v)
     {
      if(m_n>=ArraySize(m_k)) { ArrayResize(m_k,m_n+64); ArrayResize(m_v,m_n+64); }
      m_k[m_n]=k; m_v[m_n]=v;
      m_n++;
     }
   void              PutD(const string k,const double v) { Put(k,DoubleToString(v,8)); }
   void              PutL(const string k,const long v)   { Put(k,IntegerToString(v)); }
   string            Get(const string k,const string def) const
     {
      for(int i=0;i<m_n;i++) if(m_k[i]==k) return m_v[i];
      return def;
     }
   double            GetD(const string k,const double def) const { string s=Get(k,""); return s=="" ? def : StringToDouble(s); }
   long              GetL(const string k,const long def) const   { string s=Get(k,""); return s=="" ? def : StringToInteger(s); }
   int               GetI(const string k,const int def) const    { return (int)GetL(k,def); }
   void              From(const CStateStore &o) { m_n=0; for(int i=0;i<o.m_n;i++) Put(o.m_k[i],o.m_v[i]); }      // copia do que o outro leu
   string            All() const { string s=""; for(int i=0;i<m_n;i++) s+=m_k[i]+"="+m_v[i]+"\n"; return s; }

   bool              Save()
     {
      string tmp=m_file+".tmp";
      int h=FileOpen(tmp,FILE_WRITE|FILE_TXT|FILE_ANSI,0,CP_UTF8);
      if(h==INVALID_HANDLE) return false;
      for(int i=0;i<m_n;i++) FileWriteString(h,m_k[i]+"="+m_v[i]+"\r\n");
      FileWriteString(h,"checksum="+IntegerToString(Checksum())+"\r\n");
      FileFlush(h);
      FileClose(h);
      if(FileIsExist(m_file)) FileMove(m_file,0,m_file+".bak",FILE_REWRITE);
      return FileMove(tmp,0,m_file,FILE_REWRITE);
     }
   //--- 1 = ok, 0 = inexistente, -1 = corrompido
   int               Load()
     {
      if(ReadFile(m_file)) return 1;
      if(ReadFile(m_file+".tmp")) return 1;    // queda entre a gravacao e a renomeacao
      if(ReadFile(m_file+".bak")) return 1;
      m_n=0;
      return (FileIsExist(m_file) || FileIsExist(m_file+".bak")) ? -1 : 0;
     }
  };

#endif
//+------------------------------------------------------------------+
