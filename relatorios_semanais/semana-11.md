# Semana 11 (2026-11-30 a 2026-12-06)

**Horas dedicadas:** ~10 h · **Bloco do plano:** LOIO

---

## 1. Lido

Artigos diversos para a tese

## 2. Escrito

Correções nas fontes da secção 2.1 (hallmarks), começo da escrita dos relógios biológicos, machine learning e resto da introdução.

## 3. Executado

- **Comando/notebook:** `src/clocks/training_data.py`
- **Entrada:** `table_Zenodo_complete.csv`, `Expression_data_absolute_rodents_Scaled.csv`
- **Resultado:** Dados centrados para utilizar no tuning e treino dos modelos

- **Comando/notebook:** `src/clocks/hyperparameter_tuning.py`
- **Entrada:** `table_Zenodo_complete.csv`, `Expression_data_absolute_rodents_Scaled.csv`
- **Resultado:** Hiperparametros otimizados de acordo com os procedimentos do estudo para cada dataset
- **Guardado:** `results/hyperparameters_mortality_LODO.csv` e `results/hyperparameters_mortality_LOIO.csv`

- **Comando/notebook:** `src/clocks/model_training.py`
- **Entrada:** `table_Zenodo_complete.csv`, `Expression_data_absolute_rodents_Scaled.csv`
- **Resultado:** Resultados das predições dos modelos LODO e LOIO (mortalidade)
- **Guardado:** `results/predictions_mortality_LODO.csv` e `results/predictions_mortality_LOIO.csv`

## 4. Números da semana

Os números da semana são os hiperparametros corrigidos do relógio de mortalidade, que ainda não foram obitdos

## 5. Bloqueado

Calcular o tAge
Calcular o desempenho real (LOIO) do relógio de mortalidade

## 6. Decisões tomadas

  
## 7. Plano para a próxima semana

- Escrevero 2.2 (Biological Clocks) e finalizar o 2.1 (Aging) para a tese
- Obter o tAge