# Desvios do Pré registo 25/11/26

- Quando nenhum controlo do grupo tem Expected_Hazard, centrar a expressão em todos os controlos do grupo. No GSE149029 nenhum controlo tem Expected_Hazard, a centragem dá NaN em tudo e as 19 previsões saem iguais, o que dá ΔtAge zero às 3 famílias. 

- As 3 amostras de fígado do GSE124772 não têm controlos de fígado. Saem do treino e também passam a sair do teste porque não dá para calcular o efeito das intervenções.
  
# Desvios do Pré registo 04/12/26

Os modelos não convergiram, no entanto a maior diferença para a Ridge exata é 0.0126 com desvio padrão 0.1983, sendo a correlação entre ambos os modelos 0.99971 (para GSE101657)
