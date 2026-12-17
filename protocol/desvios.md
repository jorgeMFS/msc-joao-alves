# Desvios do Pré registo 25/11/26

- Quando nenhum controlo do grupo tem Expected_Hazard, centrar a expressão em todos os controlos do grupo. No GSE149029 nenhum controlo tem Expected_Hazard, a centragem dá NaN em tudo e as 19 previsões saem iguais, o que dá ΔtAge zero às 3 famílias. 

- As 3 amostras de fígado do GSE124772 não têm controlos de fígado. Saem do treino e também passam a sair do teste porque não dá para calcular o efeito das intervenções.
  
# Desvios do Pré registo 04/12/26

- Os modelos não convergiram, no entanto a maior diferença para a Ridge exata é 0.0126 com desvio padrão 0.1983, sendo a correlação entre ambos os modelos 0.99971 (para GSE101657)


# Desvios do Pré registo 08/12/26

- O grupo tratado é o mesmo dataset, intervenção, estirpe e sexo,
- O grupo controlo é o mesmo dataset, estirpe e sexo.
- Nos mutantes os controlos têm outro nome, Ames com Ames control, Snell com Snell control, GHRKO com GHRKO control, Little com Little control, e no Kl KO são os 129Sve/C57BL/6 mix.
- Saem 7 grupos de HF do PMID 34666007. O BXD63 não tem controlos, o BXD27, BXD43, BXD48 e BXD65 não têm lifespan nos controlos, e o BXD77 e o BXD84 têm um tratado e um controlo com idades diferentes, onde não dá para separar a idade do tratamento. 
- Quem vive mais deve ter hazard previsto mais baixo, por isso a correlação sai negativa. No r_LODO e no r_LOIO usa-se o −ΔtAge, para que um relógio melhor dê um r maior, como pede a regra de decisão.
- O Estimated Lifespan dos controlos de GSE149029 foi mudado para 1092, mas no preprocessamento