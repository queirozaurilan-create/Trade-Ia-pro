//+------------------------------------------------------------------+
//| News.mqh - News Protection Engine                                |
//| Ao vivo: calendario economico do MT5. Tester: arquivo CSV.       |
//| CSV (;): data_hora;utc_offset_min;moeda;impacto;evento           |
//+------------------------------------------------------------------+
#ifndef SSG_NEWS_MQH
#define SSG_NEWS_MQH
#include "Regime.mqh"

struct SNewsItem
  {
   datetime          time;       // horario do servidor
   string            name;
   bool              fomc;
  };

class CNewsEngine
  {
private:
   SNewsItem         m_items[];
   bool              m_available;
   bool              m_loaded;
   datetime          m_lastRefresh;
   int               m_cursor;

   static bool       Has(const string s,const string part) { return StringFind(s,part)>=0; }
   static bool       IsFomc(const string code)
     { return Has(code,"fomc") || Has(code,"interest-rate") || Has(code,"interest rate") || Has(code,"federal-funds") || Has(code,"federal funds"); }
   static bool       IsPriority(const string code)
     {
      if(IsFomc(code)) return true;
      if(Has(code,"cpi") || Has(code,"ppi") || Has(code,"pce") || Has(code,"nonfarm") || Has(code,"payroll")) return true;
      if(Has(code,"gdp") || Has(code,"powell") || Has(code,"fed-chair") || Has(code,"fed chair")) return true;
      return false;
     }
   void              Add(const datetime t,const string name,const bool fomc)
     {
      int n=ArraySize(m_items);
      ArrayResize(m_items,n+1,500);
      m_items[n].time=t; m_items[n].name=name; m_items[n].fomc=fomc;
     }
   void              Sort()
     {
      int n=ArraySize(m_items);
      for(int i=1;i<n;i++)       // arquivos costumam vir ordenados: insercao e suficiente
        {
         SNewsItem x=m_items[i];
         int j=i-1;
         while(j>=0 && m_items[j].time>x.time) { m_items[j+1]=m_items[j]; j--; }
         m_items[j+1]=x;
        }
     }
   bool              LoadCsv()
     {
      int flags=FILE_READ|FILE_TXT|FILE_ANSI|FILE_SHARE_READ;
      int h=FileOpen(InpNewsFile,flags,0,CP_UTF8);
      if(h==INVALID_HANDLE) h=FileOpen(InpNewsFile,flags|FILE_COMMON,0,CP_UTF8);
      if(h==INVALID_HANDLE) return false;
      ArrayResize(m_items,0,500);
      int bad=0;
      while(!FileIsEnding(h))
        {
         string line=FileReadString(h);
         StringTrimLeft(line); StringTrimRight(line);
         if(line=="" || StringSubstr(line,0,1)=="#" || StringFind(line,"data_hora")>=0) continue;
         string f[];
         if(StringSplit(line,';',f)<5) { bad++; continue; }
         datetime t=StringToTime(f[0]);
         if(t<=0) { bad++; continue; }
         string cur=f[2],imp=f[3],code=f[4];
         StringToUpper(cur); StringToUpper(imp); StringToLower(code);
         if(cur!="USD") continue;
         if(imp!="HIGH" && imp!="ALTO" && imp!="3" && !IsPriority(code)) continue;
         datetime utc=t-(int)StringToInteger(f[1])*60;
         Add(g_time.UTCToServer(utc),f[4],IsFomc(code));
        }
      FileClose(h);
      Sort();
      g_log.Event(LOG_BASIC,"NOTICIAS",StringFormat("%d eventos lidos de %s (%d linhas inválidas)",ArraySize(m_items),InpNewsFile,bad));
      return (ArraySize(m_items)>0);
     }
   bool              LoadCalendar(const datetime now)
     {
      MqlCalendarValue v[];
      ResetLastError();
      bool ok=CalendarValueHistory(v,now-86400,now+4*86400,NULL,"USD");
      if(!ok && GetLastError()!=0) return false;
      ArrayResize(m_items,0,200);
      int n=ArraySize(v);
      for(int i=0;i<n;i++)
        {
         MqlCalendarEvent e;
         if(!CalendarEventById(v[i].event_id,e)) continue;
         if(e.time_mode!=CALENDAR_TIMEMODE_DATETIME) continue;
         string code=e.event_code;
         StringToLower(code);
         if(e.importance!=CALENDAR_IMPORTANCE_HIGH && !IsPriority(code)) continue;
         Add(v[i].time,e.name,IsFomc(code));
        }
      Sort();
      return true;
     }
   static int        After(const SNewsItem &x) { return (x.fomc ? MathMax(InpFOMCMinutesAfter,InpNewsMinutesAfter) : InpNewsMinutesAfter)*60; }

public:
                     CNewsEngine():m_available(false),m_loaded(false),m_lastRefresh(0),m_cursor(0) {}

   void              Refresh(const bool force)
     {
      if(!InpEnableNewsFilter) return;
      datetime now=TimeCurrent();
      if(MQLInfoInteger(MQL_TESTER)!=0)
        {
         if(m_loaded) return;
         m_loaded=true;
         m_available=LoadCsv();
         if(!m_available) g_log.Event(LOG_BASIC,"NOTICIAS","CSV "+InpNewsFile+" indisponível no tester; política: "+EnumToString(InpNewsTesterPolicy));
         return;
        }
      int every=(m_available ? 900 : 60);
      if(!force && m_lastRefresh!=0 && now-m_lastRefresh<every) return;
      m_lastRefresh=now;
      bool ok=LoadCalendar(now);
      if(!ok) ok=LoadCsv();
      if(ok!=m_available || !m_loaded)
         g_log.Event(LOG_BASIC,"NOTICIAS",ok ? "calendário disponível" : "calendário INDISPONÍVEL; política: "+EnumToString(InpNewsUnavailablePolicy));
      m_available=ok;
      m_loaded=true;
      m_cursor=0;
     }
   bool              Available() const { return m_available; }
   int               Policy() const
     { return (MQLInfoInteger(MQL_TESTER)!=0 ? (int)InpNewsTesterPolicy : (int)InpNewsUnavailablePolicy); }
   //--- true dentro da janela de bloqueio
   bool              InWindow(const datetime now,string &name)
     {
      name="";
      if(!InpEnableNewsFilter || !m_available) return false;
      int n=ArraySize(m_items);
      while(m_cursor<n && m_items[m_cursor].time+After(m_items[m_cursor])<now-7200) m_cursor++;
      for(int i=m_cursor;i<n;i++)
        {
         if(m_items[i].time-InpNewsMinutesBefore*60>now) break;
         if(now<m_items[i].time+After(m_items[i])) { name=m_items[i].name; return true; }
        }
      return false;
     }
   //--- filtro de entrada; 'factor' multiplica o risco
   int               Check(const datetime now,double &factor,string &detail)
     {
      factor=1.0; detail="";
      if(!InpEnableNewsFilter) return BLOCK_NONE;
      if(!m_available)
        {
         int p=Policy();
         if(p==NEWS_POLICY_BLOCK) { detail="calendário indisponível"; return BLOCK_NEWS_UNAVAILABLE; }
         if(p==NEWS_POLICY_REDUCE) factor=0.5;
         return BLOCK_NONE;
        }
      string name;
      if(InWindow(now,name)) { detail=name; return BLOCK_NEWS; }
      return BLOCK_NONE;
     }
   string            NextText(const datetime now)
     {
      if(!InpEnableNewsFilter) return "Filtro desligado";
      if(!m_available) return "Indisponível";
      int n=ArraySize(m_items);
      for(int i=m_cursor;i<n;i++)
         if(m_items[i].time>now)
           {
            long min=((long)m_items[i].time-(long)now)/60;
            string nm=m_items[i].name;
            if(StringLen(nm)>20) nm=StringSubstr(nm,0,19)+"…";
            return nm+(min<120 ? StringFormat(" (%d min)",(int)min) : StringFormat(" (%d h)",(int)(min/60)));
           }
      return "Nenhuma próxima";
     }
  };

CNewsEngine g_news;

#endif
//+------------------------------------------------------------------+
