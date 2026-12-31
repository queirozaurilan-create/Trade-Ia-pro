//+------------------------------------------------------------------+
//| TimeEngine.mqh - fusos, horario de verao e sessoes               |
//| Tudo parte do horario do servidor -> UTC -> horario local.       |
//+------------------------------------------------------------------+
#ifndef SSG_TIME_MQH
#define SSG_TIME_MQH
#include "Inputs.mqh"

#define SES_ASIA    1
#define SES_LONDON  2
#define SES_NEWYORK 4

class CTimeEngine
  {
private:
   int               m_year;        // cache das datas de DST
   datetime          m_usStart,m_usEnd,m_euStart,m_euEnd;
   int               m_autoOffset;
   bool              m_autoValid;

   datetime          MakeTime(const int y,const int mo,const int d,const int h)
     {
      MqlDateTime s;
      ZeroMemory(s);
      s.year=y; s.mon=mo; s.day=d; s.hour=h;
      return StructToTime(s);
     }
   //--- n-esimo domingo do mes (n>=1) ou ultimo (n=0), na hora UTC informada
   datetime          Sunday(const int y,const int mo,const int n,const int hour)
     {
      MqlDateTime s;
      if(n>0)
        {
         datetime t=MakeTime(y,mo,1,hour);
         TimeToStruct(t,s);
         int add=(7-s.day_of_week)%7;
         return t+(add+7*(n-1))*86400;
        }
      datetime last=MakeTime(y,mo,31,hour);   // usado so para marco e outubro (31 dias)
      TimeToStruct(last,s);
      return last-s.day_of_week*86400;
     }
   void              Cache(const datetime utc)
     {
      MqlDateTime s;
      TimeToStruct(utc,s);
      if(s.year==m_year) return;
      m_year=s.year;
      m_usStart=Sunday(m_year,3,2,7);    // 02:00 EST = 07:00 UTC
      m_usEnd  =Sunday(m_year,11,1,6);   // 02:00 EDT = 06:00 UTC
      m_euStart=Sunday(m_year,3,0,1);
      m_euEnd  =Sunday(m_year,10,0,1);
     }

public:
                     CTimeEngine():m_year(0),m_usStart(0),m_usEnd(0),m_euStart(0),m_euEnd(0),m_autoOffset(0),m_autoValid(false) {}

   bool              IsUSDst(const datetime utc) { Cache(utc); return (utc>=m_usStart && utc<m_usEnd); }
   bool              IsEUDst(const datetime utc) { Cache(utc); return (utc>=m_euStart && utc<m_euEnd); }

   void              Refresh()
     {
      if(InpGMTMode!=GMT_AUTO || MQLInfoInteger(MQL_TESTER)!=0) { m_autoValid=false; return; }
      long diff=(long)TimeTradeServer()-(long)TimeGMT();
      if(MathAbs((double)diff)>15*3600) return;           // servidor sem hora valida
      m_autoOffset=(int)MathRound((double)diff/1800.0)*1800;
      m_autoValid=true;
     }
   //--- a hora da ultima cotacao nao pode estar muito a frente do relogio do servidor: se estiver, dia e sessao novos esperam
   bool              Plausible(const datetime server) const { return MQLInfoInteger(MQL_TESTER)!=0 || (long)server-(long)TimeTradeServer()<=1800; }
   int               OffsetAt(const datetime server)
     {
      if(m_autoValid) return m_autoOffset;
      int base=(int)MathRound(InpServerGMTOffset*3600.0);
      datetime utc=server-base;
      if(InpServerDST==DST_US && IsUSDst(utc)) return base+3600;
      if(InpServerDST==DST_EU && IsEUDst(utc)) return base+3600;
      return base;
     }
   datetime          ToUTC(const datetime server)      { return server-OffsetAt(server); }
   datetime          UTCToServer(const datetime utc)
     {
      datetime guess=utc+OffsetAt(utc);
      return utc+OffsetAt(guess);
     }
   datetime          NewYork(const datetime utc)       { return utc-(IsUSDst(utc) ? 4 : 5)*3600; }
   datetime          London(const datetime utc)        { return utc+(IsEUDst(utc) ? 3600 : 0); }

   //--- sessoes em horario local: Toquio 9-18, Londres 8-17, Nova York 8-17
   int               SessionMask(const datetime server)
     {
      datetime utc=ToUTC(server);
      MqlDateTime s;
      int mask=0;
      TimeToStruct(utc+9*3600,s);
      if(s.hour>=9 && s.hour<18 && s.day_of_week>=1 && s.day_of_week<=5) mask|=SES_ASIA;
      TimeToStruct(London(utc),s);
      if(s.hour>=8 && s.hour<17 && s.day_of_week>=1 && s.day_of_week<=5) mask|=SES_LONDON;
      TimeToStruct(NewYork(utc),s);
      if(s.hour>=8 && s.hour<17 && s.day_of_week>=1 && s.day_of_week<=5) mask|=SES_NEWYORK;
      return mask;
     }
   //--- indice estatistico: 0 fora, 1 Asia, 2 Londres, 3 Nova York
   int               SessionIndex(const datetime server)
     {
      int m=SessionMask(server);
      if((m & SES_NEWYORK)!=0) return 3;
      if((m & SES_LONDON)!=0)  return 2;
      if((m & SES_ASIA)!=0)    return 1;
      return 0;
     }
   //--- hora UTC em que comecou a sessao de agora (0 = fora de sessao). So anda para a frente: serve de marca para saber se comecou outra
   datetime          SessionStart(const datetime server)
     {
      int i=SessionIndex(server);
      if(i==0) return 0;
      datetime utc=ToUTC(server),loc=(i==3 ? NewYork(utc) : (i==2 ? London(utc) : utc+9*3600));
      return utc-(datetime)((long)loc%86400-(i==1 ? 9 : 8)*3600);
     }
   string            SessionName(const datetime server)
     {
      int m=SessionMask(server);
      if((m & SES_NEWYORK)!=0 && (m & SES_LONDON)!=0) return "Londres/Nova York";
      if((m & SES_NEWYORK)!=0) return "Nova York";
      if((m & SES_LONDON)!=0)  return "Londres";
      if((m & SES_ASIA)!=0)    return "Ásia";
      return "Fora de sessão";
     }
   //--- minutos em relacao ao rollover (17:00 NY): negativo = antes
   int               MinutesFromRollover(const datetime server)
     {
      MqlDateTime s;
      TimeToStruct(NewYork(ToUTC(server)),s);
      int now=s.hour*60+s.min;
      int d=now-17*60;
      if(d<-720) d+=1440;
      if(d>720)  d-=1440;
      return d;
     }
   bool              NearRollover(const datetime server,const int before,const int after)
     {
      int d=MinutesFromRollover(server);
      return (d>=-before && d<after);
     }
   //--- minutos ate sexta 17:00 NY; retorna -1 durante o fim de semana
   int               MinutesToWeekend(const datetime server)
     {
      MqlDateTime s;
      TimeToStruct(NewYork(ToUTC(server)),s);
      int now=s.hour*60+s.min;
      if(s.day_of_week==6) return -1;
      if(s.day_of_week==0) return (now<17*60 ? -1 : 5*1440);
      if(s.day_of_week==5 && now>=17*60) return -1;
      return (5-s.day_of_week)*1440+17*60-now;
     }
   bool              IsWeekendUTC(const datetime server)
     {
      MqlDateTime s;
      TimeToStruct(ToUTC(server),s);
      return (s.day_of_week==0 || s.day_of_week==6);
     }
   datetime          DayStart(const datetime server)   { return server-server%86400; }
   //--- semana iniciando na segunda-feira (01/01/1970 foi quinta)
   datetime          WeekStart(const datetime server)
     {
      long day=(long)server/86400;
      long wd=(day+3)%7;               // 0 = segunda
      return (datetime)((day-wd)*86400);
     }
   datetime          MonthStart(const datetime server)
     {
      MqlDateTime s;
      TimeToStruct(server,s);
      return MakeTime(s.year,s.mon,1,0);
     }
   //--- horario real de negociacao do simbolo
   bool              MarketOpen(const string sym,const datetime server)
     {
      MqlDateTime s;
      TimeToStruct(server,s);
      long sec=(long)server%86400;
      datetime from=0,to=0;
      for(uint i=0;i<10;i++)
        {
         if(!SymbolInfoSessionTrade(sym,(ENUM_DAY_OF_WEEK)s.day_of_week,i,from,to)) break;
         long a=(long)from,b=(long)to;
         if(b==0) b=86400;
         if(sec>=a && sec<b) return true;
        }
      return false;
     }
  };

CTimeEngine g_time;

#endif
//+------------------------------------------------------------------+
