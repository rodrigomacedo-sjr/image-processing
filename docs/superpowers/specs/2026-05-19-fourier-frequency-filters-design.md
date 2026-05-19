# Design: AT6 Filtragem no Dominio da Frequencia

## Objetivo

Criar a atividade 6 em `atvs/filtragem-dominio-freq`, usando Python, OpenCV e NumPy. O codigo deve seguir o estilo das atividades anteriores: arquivos pequenos, funcoes simples, nomes claros, prints de progresso e saidas salvas em `outputs/`.

## Escopo

- Ler as imagens `figura1.tif` ate `figura8.tif` em escala de cinza.
- Calcular a DFT 2D com `cv2.dft`.
- Centralizar o espectro com `np.fft.fftshift`.
- Visualizar o espectro com `log(1 + magnitude)`.
- Implementar filtros por formula:
  - passa-baixa;
  - passa-alta;
  - passa-faixa;
  - notch/rejeita-notch.
- Aplicar os filtros mais adequados para reduzir ruido periodico.
- Na `figura8.tif`, usar filtro notch para tentar reduzir a regiao branca defeituosa.
- Fazer o extra: inserir ruido artificial no espectro de uma imagem sem ruido e reconstruir a imagem.
- Gerar `AT6_RodrigoJunior.zip`.

## Organizacao Dos Arquivos

Os arquivos principais serao:

- `main.py`: le imagens, escolhe filtros por imagem e salva resultados.
- `fourier.py`: DFT, IDFT, espectro e aplicacao do filtro no dominio da frequencia.
- `passa_baixa.py`: filtros passa-baixa ideal, Butterworth e Gaussiano.
- `passa_alta.py`: filtros passa-alta ideal, Butterworth e Gaussiano.
- `passa_faixa.py`: filtro rejeita-faixa e passa-faixa.
- `notch.py`: filtros notch para remover frequencias pontuais.
- `README.md`: explicacao basica da atividade e como executar.
- `outputs/`: imagens geradas.

## Fluxo Do Programa

1. Criar a pasta `outputs`.
2. Buscar `figura*.tif`.
3. Para cada imagem:
   - carregar em escala de cinza;
   - calcular DFT;
   - salvar imagem original;
   - salvar espectro completo;
   - criar o filtro escolhido para aquela imagem;
   - multiplicar `F(u,v) * H(u,v)`;
   - salvar o espectro filtrado;
   - aplicar IDFT e salvar a imagem reconstruida.
4. Rodar o extra em uma imagem escolhida, colocando pontos artificiais no espectro e salvando o resultado.
5. Compactar a pasta no arquivo `AT6_RodrigoJunior.zip`.

## Decisoes Tecnicas

- Usar `cv2.dft` e `cv2.idft`, como pedido na atividade.
- Usar padding simples para tamanho otimo com `cv2.getOptimalDFTSize`, sem deixar o codigo complexo.
- Criar filtros como matrizes reais com valores entre 0 e 1.
- Manter parametros de filtro em uma lista/dicionario no `main.py`, para ficar facil ajustar por imagem.
- Salvar arquivos PNG em vez de abrir janelas com `cv2.imshow`, porque isso facilita conferir a entrega.

## Teste E Verificacao

- Testar as funcoes de filtro com matrizes pequenas para confirmar formato, centro e faixa de valores.
- Rodar `main.py` e verificar se todos os outputs principais foram criados.
- Conferir se o zip final existe com o nome correto.

