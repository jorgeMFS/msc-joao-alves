# Semana 12 (2026-12-07 a 2026-12-13)

**Horas dedicadas:** ~10 h · **Bloco do plano:** LOIO

---

## 1. Lido

Artigos diversos para a tese

## 2. Escrito

- Tabela do efeito das intervenções relacionada com os hallmarks of aging.
- Aging clocks
- Introdução a machine learning

- Conclusão da hipótese primária
- Conclusão da hipótese secundária

## 3. Executado

- **Comando/notebook:** `src/clocks/tage_control.py.py`
- **Entrada:** `results/predictions_age_LODO.csv`, `results/predictions_mortality_LODO.csv`, `results/predictions_mortality_LOIO.csv`
- **Resultado:** Calculo do tAge e lifespan effect para LOIO e LODO mortality e LODO chronoage
- - **Guardado:** `results/tage_LODO.csv.csv`, `results/tage_LOIO.csv`, `results/tage_LODO_chronoage.csv`, `results/family_mean_LODO.csv`, `results/family_mean_LOIO.csv`, `results/family_mean_LODO_chronoage.csv`

- **Comando/notebook:** `experiments/LODO_LOIO/R_LODO_LOIO_mortality.py`
- **Entrada:** `results/family_mean_LODO.csv`, `results/family_mean_LOIO.csv`
- **Resultado:** Cálculo do IC 90% com bootstrap do r_diff entre o LODO e o LOIO para mortalidade
- **Guardado:** `results/primary_result.csv`

- **Comando/notebook:** `experiments/LODO_LOIO/R_LODO_chronoage_LOIO_mortality`
- **Entrada:** `results/family_mean_LOIO.csv`, `results/family_mean_LODO_chronoage.csv`
- **Resultado:** Cálculo do IC 90% com bootstrap do r_diff entre o LODO chronoage e o LOIO mortalidade
- **Guardado:** `results/secondary_result.csv`

## 4. Números da semana


**Primary Results**
scenario	r_LODO	            r_LOIO	        difference	    CI90_lower	    CI90_upper
1092 days	0.574255781	        0.471224286 	0.103031495	    -0.019317155	0.253968605
1022 days	0.57629863	        0.469265359 	0.107033271 	-0.017615449	0.259501345

**Secondary Results**
scenario	r_LODO_chronoage	 r_LOIO	        difference	    CI90_lower	    CI90_upper
1092 days	0.590455139	         0.471224286	-0.119230853	-0.31548394	    0.059988767
1022 days	0.586975346	         0.469265359	-0.117709987	-0.318446286	0.063367977


## 5. Bloqueado

Calcular o tAge para o LODO_Control

## 6. Decisões tomadas

Usar dois cenários, um com com o Lifespan dos controlos do GSE149029 igual a 1092 dias e outro a 1022, de acordo com o sexo dos ratos (Dollé et al.)
  
## 7. Plano para a próxima semana

- Começar a escrever artigo
- Obter o tAge do controlo