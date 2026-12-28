//+------------------------------------------------------------------+
//| SSG_ExportNews.mq5 - exporta o calendario do MT5 para o CSV      |
//| usado no Strategy Tester. Execute em um grafico AO VIVO/DEMO.    |
//+------------------------------------------------------------------+
#property copyright "SMC SMART GRID SNIPER EA"
#property version   "1.00"
#property script_show_inputs

input datetime InpFrom     = D'2024.01.01 00:00';  // Início
input datetime InpTo       = D'2027.01.01 00:00';  // Fim
input string   InpCurrency = "USD";                // Moeda
input bool     InpOnlyHigh = false;                // Somente alto impacto
input string   InpFile     = "SSG_news.csv";       // Arquivo (Common\Files)

void OnStart()
  {
   //--- o calendario responde no horario do servidor; grava o fuso em cada linha
   int offset=(int)MathRound((double)((long)TimeTradeServer()-(long)TimeGMT())/1800.0)*30;
   int h=FileOpen(InpFile,FILE_WRITE|FILE_TXT|FILE_ANSI|FILE_COMMON,0,CP_UTF8);
   if(h==INVALID_HANDLE) { Alert("Falha ao criar ",InpFile,", erro ",GetLastError()); return; }
   FileWriteString(h,"data_hora;utc_offset_min;moeda;impacto;evento\r\n");
   int total=0;
   for(datetime a=InpFrom;a<InpTo && !IsStopped();a+=30*86400)
     {
      MqlCalendarValue v[];
      datetime b=(datetime)MathMin((long)(a+30*86400-1),(long)InpTo);
      ResetLastError();
      if(!CalendarValueHistory(v,a,b,NULL,InpCurrency))
        {
         if(GetLastError()!=0) Print("Aviso: período ",TimeToString(a)," erro ",GetLastError());
         continue;
        }
      int n=ArraySize(v);
      for(int i=0;i<n;i++)
        {
         MqlCalendarEvent e;
         if(!CalendarEventById(v[i].event_id,e) || e.time_mode!=CALENDAR_TIMEMODE_DATETIME) continue;
         if(e.importance==CALENDAR_IMPORTANCE_NONE || e.importance==CALENDAR_IMPORTANCE_LOW) continue;
         if(InpOnlyHigh && e.importance!=CALENDAR_IMPORTANCE_HIGH) continue;
         string imp=(e.importance==CALENDAR_IMPORTANCE_HIGH ? "HIGH" : "MEDIUM");
         FileWriteString(h,TimeToString(v[i].time,TIME_DATE|TIME_MINUTES)+";"+IntegerToString(offset)+";"+InpCurrency+";"+imp+";"+e.event_code+"\r\n");
         total++;
        }
     }
   FileClose(h);
   Alert(total," eventos exportados para Common\\Files\\",InpFile);
  }
//+------------------------------------------------------------------+
