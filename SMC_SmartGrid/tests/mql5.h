// Camada MQL5 -> C++ para testes. Declara apenas o que o EA utiliza.
#pragma once
#include <string>
#include <vector>
#include <cstring>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cfloat>
#include <type_traits>
typedef unsigned long ulong; typedef unsigned int uint; typedef unsigned short ushort; typedef unsigned char uchar;
typedef long datetime;
enum color : unsigned int { clrWhite=0xFFFFFF };
constexpr color RGBC(int r,int g,int b){ return (color)(r|(g<<8)|(b<<16)); }

struct MString {
  std::string s;
  MString() {}
  MString(const char* c):s(c?c:"") {}
  MString(const std::string& x):s(x) {}
  template<class T,class=std::enable_if_t<std::is_arithmetic<T>::value||std::is_enum<T>::value>> MString(T)=delete;
  MString& operator+=(const MString& o){ s+=o.s; return *this; }
};
inline MString operator+(const MString&a,const MString&b){ return MString(a.s+b.s); }
inline bool operator==(const MString&a,const MString&b){ return a.s==b.s; }
inline bool operator!=(const MString&a,const MString&b){ return a.s!=b.s; }

template<class T> struct MArr {
  std::vector<T> v;
  void chk(long i) const { if(i<0||(size_t)i>=v.size()){ fprintf(stderr,"ARRAY OUT OF RANGE %ld/%zu\n",i,v.size()); abort(); } }
  T& operator[](long i){ chk(i); return v[(size_t)i]; }
  const T& operator[](long i) const { chk(i); return v[(size_t)i]; }
};
template<> struct MArr<bool>;
template<class T> int ArraySize(const MArr<T>&a){ return (int)a.v.size(); }
template<class T> int ArrayResize(MArr<T>&a,int n,int res=0){ if(res>0) a.v.reserve((size_t)(n+res)); a.v.resize((size_t)n); return n; }
template<class T> void ZeroMemory(T& x){ x=T(); }

#define INVALID_HANDLE (-1)
#define EMPTY_VALUE DBL_MAX
#define INIT_SUCCEEDED 0
#define INIT_FAILED 1
#define INIT_PARAMETERS_INCORRECT 32767
enum ENUM_TIMEFRAMES { PERIOD_CURRENT=0,PERIOD_M1=1,PERIOD_M5=5,PERIOD_M15=15,PERIOD_M30=30,PERIOD_H1=16385,PERIOD_H4=16388,PERIOD_D1=16408 };
enum ENUM_DAY_OF_WEEK { SUNDAY,MONDAY,TUESDAY,WEDNESDAY,THURSDAY,FRIDAY,SATURDAY };
enum ENUM_MA_METHOD { MODE_SMA,MODE_EMA }; enum ENUM_APPLIED_PRICE { PRICE_CLOSE=1 };
enum { FILE_READ=1,FILE_WRITE=2,FILE_BIN=4,FILE_CSV=8,FILE_TXT=16,FILE_ANSI=32,FILE_UNICODE=64,FILE_SHARE_READ=128,FILE_SHARE_WRITE=256,FILE_REWRITE=512,FILE_COMMON=4096 };
enum ENUM_FILE_POSITION { F_SET,F_CUR,F_END };
#undef SEEK_END
#define SEEK_END F_END
#define CP_UTF8 65001
enum { TIME_DATE=1,TIME_MINUTES=2,TIME_SECONDS=4 };
struct MqlDateTime { int year,mon,day,hour,min,sec,day_of_week,day_of_year; };
struct MqlRates { datetime time=0; double open=0,high=0,low=0,close=0; long tick_volume=0; int spread=0; long real_volume=0; };
struct MqlTick { datetime time; double bid,ask,last; ulong volume; long time_msc; uint flags; double volume_real; };

enum ENUM_SYMBOL_INFO_DOUBLE { SYMBOL_BID,SYMBOL_ASK,SYMBOL_POINT,SYMBOL_TRADE_TICK_SIZE,SYMBOL_TRADE_TICK_VALUE,SYMBOL_TRADE_TICK_VALUE_PROFIT,SYMBOL_TRADE_TICK_VALUE_LOSS,
  SYMBOL_TRADE_CONTRACT_SIZE,SYMBOL_VOLUME_MIN,SYMBOL_VOLUME_MAX,SYMBOL_VOLUME_STEP,SYMBOL_VOLUME_LIMIT,SYMBOL_SWAP_LONG,SYMBOL_SWAP_SHORT };
enum ENUM_SYMBOL_INFO_INTEGER { SYMBOL_DIGITS,SYMBOL_TRADE_STOPS_LEVEL,SYMBOL_TRADE_FREEZE_LEVEL,SYMBOL_FILLING_MODE,SYMBOL_TRADE_EXEMODE,SYMBOL_TRADE_MODE,SYMBOL_ORDER_MODE,SYMBOL_SWAP_MODE };
enum { SYMBOL_FILLING_FOK=1,SYMBOL_FILLING_IOC=2 };
enum { SYMBOL_ORDER_MARKET=1,SYMBOL_ORDER_SL=16,SYMBOL_ORDER_TP=32 };
enum ENUM_SYMBOL_SWAP_MODE { SYMBOL_SWAP_MODE_DISABLED,SYMBOL_SWAP_MODE_POINTS };
enum ENUM_SYMBOL_TRADE_EXECUTION { SYMBOL_TRADE_EXECUTION_REQUEST,SYMBOL_TRADE_EXECUTION_INSTANT,SYMBOL_TRADE_EXECUTION_MARKET,SYMBOL_TRADE_EXECUTION_EXCHANGE };
enum ENUM_SYMBOL_TRADE_MODE { SYMBOL_TRADE_MODE_DISABLED,SYMBOL_TRADE_MODE_LONGONLY,SYMBOL_TRADE_MODE_SHORTONLY,SYMBOL_TRADE_MODE_CLOSEONLY,SYMBOL_TRADE_MODE_FULL };
enum ENUM_ACCOUNT_INFO_DOUBLE { ACCOUNT_BALANCE,ACCOUNT_EQUITY,ACCOUNT_MARGIN,ACCOUNT_MARGIN_FREE,ACCOUNT_MARGIN_LEVEL,ACCOUNT_PROFIT,ACCOUNT_CREDIT };
enum ENUM_ACCOUNT_INFO_INTEGER { ACCOUNT_LOGIN,ACCOUNT_LEVERAGE,ACCOUNT_MARGIN_MODE,ACCOUNT_TRADE_ALLOWED,ACCOUNT_TRADE_EXPERT,ACCOUNT_TRADE_MODE };
enum ENUM_ACCOUNT_INFO_STRING { ACCOUNT_CURRENCY,ACCOUNT_SERVER };
enum ENUM_ACCOUNT_MARGIN_MODE { ACCOUNT_MARGIN_MODE_RETAIL_NETTING,ACCOUNT_MARGIN_MODE_EXCHANGE,ACCOUNT_MARGIN_MODE_RETAIL_HEDGING };
enum ENUM_ACCOUNT_TRADE_MODE { ACCOUNT_TRADE_MODE_DEMO,ACCOUNT_TRADE_MODE_CONTEST,ACCOUNT_TRADE_MODE_REAL };
enum ENUM_MQL_INFO_INTEGER { MQL_TESTER,MQL_OPTIMIZATION,MQL_VISUAL_MODE,MQL_TRADE_ALLOWED };
enum ENUM_TERMINAL_INFO_INTEGER { TERMINAL_CONNECTED,TERMINAL_TRADE_ALLOWED,TERMINAL_SCREEN_DPI };
enum ENUM_POSITION_PROPERTY_INTEGER { POSITION_MAGIC,POSITION_TYPE,POSITION_TIME,POSITION_IDENTIFIER };
enum ENUM_POSITION_PROPERTY_DOUBLE { POSITION_VOLUME,POSITION_PRICE_OPEN,POSITION_SL,POSITION_TP,POSITION_PROFIT,POSITION_SWAP,POSITION_PRICE_CURRENT };
enum ENUM_POSITION_PROPERTY_STRING { POSITION_SYMBOL,POSITION_COMMENT };
enum ENUM_POSITION_TYPE { POSITION_TYPE_BUY,POSITION_TYPE_SELL };
enum ENUM_ORDER_PROPERTY_INTEGER { ORDER_MAGIC,ORDER_TYPE }; enum ENUM_ORDER_PROPERTY_STRING { ORDER_SYMBOL };
enum ENUM_DEAL_PROPERTY_INTEGER { DEAL_TYPE,DEAL_TIME,DEAL_MAGIC,DEAL_ENTRY,DEAL_POSITION_ID };
enum ENUM_DEAL_PROPERTY_DOUBLE { DEAL_PROFIT,DEAL_SWAP,DEAL_COMMISSION,DEAL_FEE,DEAL_VOLUME };
enum ENUM_DEAL_PROPERTY_STRING { DEAL_SYMBOL,DEAL_COMMENT };
enum ENUM_DEAL_TYPE { DEAL_TYPE_BUY,DEAL_TYPE_SELL,DEAL_TYPE_BALANCE,DEAL_TYPE_CREDIT,DEAL_TYPE_BONUS }; enum ENUM_DEAL_ENTRY { DEAL_ENTRY_IN,DEAL_ENTRY_OUT };
enum ENUM_ORDER_TYPE { ORDER_TYPE_BUY,ORDER_TYPE_SELL,ORDER_TYPE_BUY_LIMIT,ORDER_TYPE_SELL_LIMIT };
enum ENUM_ORDER_TYPE_FILLING { ORDER_FILLING_FOK,ORDER_FILLING_IOC,ORDER_FILLING_RETURN };
enum ENUM_TRADE_REQUEST_ACTIONS { TRADE_ACTION_NONE_=0,TRADE_ACTION_DEAL=1,TRADE_ACTION_SLTP=6,TRADE_ACTION_REMOVE=8 };
enum { TRADE_RETCODE_REQUOTE=10004,TRADE_RETCODE_REJECT=10006,TRADE_RETCODE_PLACED=10008,TRADE_RETCODE_DONE=10009,TRADE_RETCODE_DONE_PARTIAL=10010,TRADE_RETCODE_ERROR=10011,TRADE_RETCODE_TIMEOUT=10012,
  TRADE_RETCODE_INVALID_VOLUME=10014,TRADE_RETCODE_INVALID_STOPS=10016,TRADE_RETCODE_MARKET_CLOSED=10018,TRADE_RETCODE_NO_MONEY=10019,TRADE_RETCODE_PRICE_CHANGED=10020,TRADE_RETCODE_PRICE_OFF=10021,TRADE_RETCODE_NO_CHANGES=10025,
  TRADE_RETCODE_INVALID_FILL=10030,TRADE_RETCODE_CONNECTION=10031 };
struct MqlTradeRequest { ENUM_TRADE_REQUEST_ACTIONS action; ulong magic,order; MString symbol; double volume,price,stoplimit,sl,tp; ulong deviation; ENUM_ORDER_TYPE type; ENUM_ORDER_TYPE_FILLING type_filling; int type_time; datetime expiration; MString comment; ulong position,position_by; };
struct MqlTradeResult { uint retcode; ulong deal,order; double volume,price,bid,ask; MString comment; uint request_id; int retcode_external; };
struct MqlTradeCheckResult { uint retcode; double balance,equity,profit,margin,margin_free,margin_level; MString comment; };
enum ENUM_TRADE_TRANSACTION_TYPE { TRADE_TRANSACTION_DEAL_ADD=6,TRADE_TRANSACTION_HISTORY_ADD=3 };
struct MqlTradeTransaction { ulong deal,order; MString symbol; ENUM_TRADE_TRANSACTION_TYPE type; };
enum ENUM_CAL_TM { CALENDAR_TIMEMODE_DATETIME }; enum ENUM_CAL_IMP { CALENDAR_IMPORTANCE_NONE,CALENDAR_IMPORTANCE_LOW,CALENDAR_IMPORTANCE_MODERATE,CALENDAR_IMPORTANCE_HIGH };
struct MqlCalendarValue { ulong id,event_id; datetime time; };
struct MqlCalendarEvent { ulong id; ENUM_CAL_TM time_mode; ENUM_CAL_IMP importance; MString name,event_code; };
enum ENUM_STATISTICS { STAT_EQUITY_DDREL_PERCENT };
// objetos graficos
enum ENUM_OBJECT { OBJ_HLINE=1,OBJ_TREND=2,OBJ_RECTANGLE=16,OBJ_TEXT=101,OBJ_LABEL=102,OBJ_BUTTON=103,OBJ_RECTANGLE_LABEL=110,OBJ_ARROW_BUY=36,OBJ_ARROW_SELL=37 };
enum ENUM_OBJECT_PROPERTY_INTEGER { OBJPROP_COLOR,OBJPROP_STYLE,OBJPROP_WIDTH,OBJPROP_BACK,OBJPROP_SELECTABLE,OBJPROP_HIDDEN,OBJPROP_RAY_RIGHT,OBJPROP_ANCHOR,OBJPROP_FONTSIZE,OBJPROP_XDISTANCE,OBJPROP_YDISTANCE,OBJPROP_XSIZE,OBJPROP_YSIZE,
  OBJPROP_BGCOLOR,OBJPROP_BORDER_TYPE,OBJPROP_BORDER_COLOR,OBJPROP_CORNER,OBJPROP_STATE,OBJPROP_TIMEFRAMES,OBJPROP_FILL,OBJPROP_TIME };
enum ENUM_OBJECT_PROPERTY_DOUBLE { OBJPROP_PRICE }; enum ENUM_OBJECT_PROPERTY_STRING { OBJPROP_TEXT,OBJPROP_FONT,OBJPROP_TOOLTIP };
enum ENUM_ANCHOR_POINT { ANCHOR_LEFT_UPPER,ANCHOR_LEFT,ANCHOR_LEFT_LOWER,ANCHOR_LOWER,ANCHOR_RIGHT_LOWER,ANCHOR_RIGHT,ANCHOR_RIGHT_UPPER,ANCHOR_UPPER,ANCHOR_CENTER };
enum ENUM_LINE_STYLE { STYLE_SOLID,STYLE_DASH,STYLE_DOT,STYLE_DASHDOT }; enum { CORNER_LEFT_UPPER,BORDER_FLAT=0 };
enum { OBJ_NO_PERIODS=0,OBJ_ALL_PERIODS=0x1fffff }; enum { CHARTEVENT_OBJECT_CLICK=1 };

#define API __attribute__((visibility("default")))
API extern MString g_curSymbol;
#define _Symbol g_curSymbol
// tempo
API datetime TimeCurrent(); API datetime TimeLocal(); API datetime TimeTradeServer(); API datetime TimeGMT();
API void TimeToStruct(datetime,MqlDateTime&); API datetime StructToTime(MqlDateTime&);
API MString TimeToString(datetime,int f=TIME_DATE|TIME_MINUTES); API datetime StringToTime(const MString&);
API ulong GetMicrosecondCount(); API ulong GetTickCount64(); API void Sleep(int);
// texto
API int StringFind(const MString&,const MString&,int st=0); API MString StringSubstr(const MString&,int,int n=-1); API int StringLen(const MString&);
API int StringReplace(MString&,const MString&,const MString&); API int StringTrimLeft(MString&); API int StringTrimRight(MString&);
API bool StringToUpper(MString&); API bool StringToLower(MString&); API ushort StringGetCharacter(const MString&,int);
API int StringSplit(const MString&,ushort,MArr<MString>&); API double StringToDouble(const MString&); API long StringToInteger(const MString&);
API MString IntegerToString(long); API MString DoubleToString(double,int d=8); API MString EnumToString(ENUM_TIMEFRAMES);
inline const char* fmtArg(const MString&s){ return s.s.c_str(); } template<class T> T fmtArg(T x){ return x; }
API std::string fixFmt(const char*);
template<class...A> MString StringFormat(const MString& f,const A&...a){ std::string g=fixFmt(f.s.c_str()); int n=snprintf(nullptr,0,g.c_str(),fmtArg(a)...); std::string r((size_t)n+1,0); snprintf(&r[0],(size_t)n+1,g.c_str(),fmtArg(a)...); r.resize((size_t)n); return MString(r); }
inline std::string asStr(const MString&s){ return s.s; } inline std::string asStr(const char*s){ return s; } template<class T> std::string asStr(T x){ return std::to_string(x); }
API void hostPrint(const std::string&); API void hostAlert(const std::string&);
template<class...A> void Print(const A&...a){ std::string r; ((r+=asStr(a)),...); hostPrint(r); }
template<class...A> void Alert(const A&...a){ std::string r; ((r+=asStr(a)),...); hostAlert(r); }
API bool SendNotification(const MString&);
// matematica
template<class A,class B> std::common_type_t<A,B> MathMax(A a,B b){ return a>b?a:b; }
template<class A,class B> std::common_type_t<A,B> MathMin(A a,B b){ return a<b?a:b; }
inline double MathAbs(double x){ return std::fabs(x);} inline int MathAbs(int x){ return x<0?-x:x; }
inline double MathFloor(double x){ return std::floor(x);} inline double MathCeil(double x){ return std::ceil(x);} inline double MathRound(double x){ return std::round(x);}
inline double MathPow(double a,double b){ return std::pow(a,b);} inline double MathSqrt(double a){ return std::sqrt(a);} inline double MathLog10(double a){ return std::log10(a);}
inline bool MathIsValidNumber(double x){ return std::isfinite(x);} API double NormalizeDouble(double,int); API void MathSrand(uint); API int MathRand();
// ambiente
API int GetLastError(); API void ResetLastError(); API long ChartID(); API void ChartRedraw(long); API bool EventSetTimer(int); API void EventKillTimer(); inline bool IsStopped(){return false;}
API long MQLInfoInteger(int); API long TerminalInfoInteger(int); API double TesterStatistics(int);
API double AccountInfoDouble(int); API long AccountInfoInteger(int); API MString AccountInfoString(int);
API double SymbolInfoDouble(const MString&,ENUM_SYMBOL_INFO_DOUBLE); API long SymbolInfoInteger(const MString&,ENUM_SYMBOL_INFO_INTEGER);
API bool SymbolInfoTick(const MString&,MqlTick&); API bool SymbolInfoSessionTrade(const MString&,ENUM_DAY_OF_WEEK,uint,datetime&,datetime&);
// series
API datetime iTime(const MString&,ENUM_TIMEFRAMES,int); API double iClose(const MString&,ENUM_TIMEFRAMES,int); API int Bars(const MString&,ENUM_TIMEFRAMES);
API int CopyRates(const MString&,ENUM_TIMEFRAMES,int,int,MArr<MqlRates>&); API int PeriodSeconds(ENUM_TIMEFRAMES);
API int iMA(const MString&,ENUM_TIMEFRAMES,int,int,ENUM_MA_METHOD,int); API int iADX(const MString&,ENUM_TIMEFRAMES,int); API int iATR(const MString&,ENUM_TIMEFRAMES,int);
API int iRSI(const MString&,ENUM_TIMEFRAMES,int,int); API int iBands(const MString&,ENUM_TIMEFRAMES,int,int,double,int); API int CopyBuffer(int,int,int,int,MArr<double>&); API bool IndicatorRelease(int);
// negociacao
[[nodiscard]] API bool OrderCalcProfit(ENUM_ORDER_TYPE,const MString&,double,double,double,double&); [[nodiscard]] API bool OrderCalcMargin(ENUM_ORDER_TYPE,const MString&,double,double,double&);
[[nodiscard]] API bool OrderCheck(const MqlTradeRequest&,MqlTradeCheckResult&); [[nodiscard]] API bool OrderSend(const MqlTradeRequest&,MqlTradeResult&);
API int PositionsTotal(); API ulong PositionGetTicket(int); API bool PositionSelectByTicket(ulong); API bool PositionSelect(const MString&);
API long PositionGetInteger(ENUM_POSITION_PROPERTY_INTEGER); API double PositionGetDouble(ENUM_POSITION_PROPERTY_DOUBLE); API MString PositionGetString(ENUM_POSITION_PROPERTY_STRING);
API int OrdersTotal(); API ulong OrderGetTicket(int); API long OrderGetInteger(ENUM_ORDER_PROPERTY_INTEGER); API MString OrderGetString(ENUM_ORDER_PROPERTY_STRING);
API bool HistorySelect(datetime,datetime); API bool HistorySelectByPosition(long); API int HistoryDealsTotal(); API ulong HistoryDealGetTicket(int);
API long HistoryDealGetInteger(ulong,ENUM_DEAL_PROPERTY_INTEGER); API bool HistoryDealGetInteger(ulong,ENUM_DEAL_PROPERTY_INTEGER,long&); API bool HistoryDealGetDouble(ulong,ENUM_DEAL_PROPERTY_DOUBLE,double&); API double HistoryDealGetDouble(ulong,ENUM_DEAL_PROPERTY_DOUBLE); API MString HistoryDealGetString(ulong,ENUM_DEAL_PROPERTY_STRING);
API bool CalendarValueHistory(MArr<MqlCalendarValue>&,datetime,datetime,decltype(NULL),const MString&); API bool CalendarEventById(ulong,MqlCalendarEvent&);
// variaveis globais
API bool GlobalVariableCheck(const MString&); API datetime GlobalVariableSet(const MString&,double); API bool GlobalVariableGet(const MString&,double&); API bool GlobalVariableTemp(const MString&);
API bool GlobalVariableSetOnCondition(const MString&,double,double); API bool GlobalVariableDel(const MString&); API int GlobalVariablesTotal(); API MString GlobalVariableName(int); API datetime GlobalVariableTime(const MString&); API void GlobalVariablesFlush();
// arquivos
API int FileOpen(const MString&,int,int d=0,uint cp=0); API void FileClose(int); API ulong FileSize(int); API uint FileWriteString(int,const MString&); API bool FileSeek(int,long,ENUM_FILE_POSITION);
API void FileFlush(int); API bool FileIsEnding(int); API MString FileReadString(int); API bool FileMove(const MString&,int,const MString&,int); API bool FileIsExist(const MString&,int c=0);
// objetos
API bool ObjectCreate(long,const MString&,ENUM_OBJECT,int,datetime,double,datetime t2=0,double p2=0); API bool ObjectDelete(long,const MString&); API int ObjectFind(long,const MString&); API int ObjectsDeleteAll(long,const MString&);
API bool ObjectSetInteger(long,const MString&,ENUM_OBJECT_PROPERTY_INTEGER,long); API bool ObjectSetInteger(long,const MString&,ENUM_OBJECT_PROPERTY_INTEGER,int,long);
API bool ObjectSetDouble(long,const MString&,ENUM_OBJECT_PROPERTY_DOUBLE,double); API bool ObjectSetString(long,const MString&,ENUM_OBJECT_PROPERTY_STRING,const MString&);
API long ObjectGetInteger(long,const MString&,ENUM_OBJECT_PROPERTY_INTEGER); API double ObjectGetDouble(long,const MString&,ENUM_OBJECT_PROPERTY_DOUBLE);
