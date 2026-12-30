//+------------------------------------------------------------------+
//| PresetList.mqh - gerado por tools/gerar_presets.py: nao editar     |
//| nome | estrategia | tempo operacional                              |
//+------------------------------------------------------------------+
#ifndef SSG_PRESETLIST_MQH
#define SSG_PRESETLIST_MQH

string PresetTable()
  {
   string t=";";
   t+="BTC_Aggressive|0|15;";
   t+="BTC_Conservative|0|16385;";
   t+="BTC_DayTrade_GRID_OFF|0|5;";
   t+="BTC_DayTrade_GRID_ON|0|5;";
   t+="BTC_DayTrade_M5|8|5;";
   t+="BTC_Fogo_30|0|5;";
   t+="BTC_Fogo_GRID|0|5;";
   t+="BTC_Fogo_Video_30|10|1;";
   t+="BTC_Impulso_H1_R025|6|16385;";
   t+="BTC_Impulso_H1|6|16385;";
   t+="BTC_Impulso_H4|6|16388;";
   t+="BTC_Moderate|0|30;";
   t+="BTC_Pontuacao_H4_R025|7|16388;";
   t+="BTC_Pontuacao_H4|7|16388;";
   t+="BTC_Pontuacao_Original_H4|7|16388;";
   t+="BTC_Rapido_M1|0|1;";
   t+="BTC_Recuo_M15|7|15;";
   t+="BTC_Regra_Video|10|1;";
   t+="BTC_Scalping_M1|0|1;";
   t+="BTC_Scalping_M5|0|5;";
   t+="BTC_SmartGrid|3|16385;";
   t+="BTC_TrendFollowing|2|16385;";
   t+="ETH_Impulso_H1_R025|6|16385;";
   t+="ETH_Impulso_H1|6|16385;";
   t+="ETH_Pontuacao_H4_R025|7|16388;";
   t+="ETH_Pontuacao_H4|7|16388;";
   t+="ETH_Pontuacao_Original_H4|7|16388;";
   t+="ETH_Recuo_M15|7|15;";
   t+="XAU_Aggressive|0|15;";
   t+="XAU_Conservative|0|16385;";
   t+="XAU_DayTrade_GRID_OFF|0|5;";
   t+="XAU_DayTrade_GRID_ON|0|5;";
   t+="XAU_Moderate|0|30;";
   t+="XAU_Pontuacao_H4_R025|7|16388;";
   t+="XAU_Pontuacao_H4|7|16388;";
   t+="XAU_Pontuacao_Original_H4|7|16388;";
   t+="XAU_Rapido_M1|0|1;";
   t+="XAU_Recuo_M15|7|15;";
   t+="XAU_Regra_Video|10|1;";
   t+="XAU_Scalping_M1|0|1;";
   t+="XAU_Scalping_M5|0|5;";
   t+="XAU_SmartGrid|3|16385;";
   t+="XAU_TrendFollowing|2|16385;";
   return t;
  }

#endif
