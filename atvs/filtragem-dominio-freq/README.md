Atividade 6 - Filtragem no Dominio da Frequencia

Lógica no `main.py`:
A) Pego cada `figura*.tif` e leio em escala de cinza.
B) Faço a DFT com `cv2.dft`.
C) Uso `np.fft.fftshift` pra deixar o centro da imagem como origem das frequencias, igual nos slides.
D) Pra mostrar o espectro, calculo a magnitude e aplico `log(1 + magnitude)`.
E) Crio o filtro `H(u,v)` do mesmo tamanho do espectro.
F) Aplico o filtro multiplicando ponto a ponto: `G(u,v) = H(u,v) * F(u,v)`.
G) Salvo o espectro de `G(u,v)` e volto pra imagem com `cv2.idft`.

Por imagem eu salvo 4 arquivos:
- `figuraX_1_original.png`
- `figuraX_2_espectro.png`
- `figuraX_3_espectro_filtrado.png`
- `figuraX_4_reconstruida.png`

Filtros implementados:
- passa-baixa ideal, Butterworth e Gaussiano;
- passa-alta ideal, Butterworth e Gaussiano;
- rejeita-faixa Butterworth;
- passa-faixa Butterworth;
- notch rejeita ideal, Butterworth e Gaussiano.

Filtro usado em cada figura:
- `figura1.tif`: passa-baixa Gaussiano. Serve pra suavizar, cortando mais as altas frequencias.
- `figura2.tif`: notch Butterworth. Detecto os picos fortes fora do centro e corto esses pontos.
- `figura3.tif`: notch Butterworth. Mesma ideia: tirar ruido periodico pelos picos simetricos.
- `figura4.tif`: notch Butterworth. Usei mais picos porque o ruido aparece mais espalhado.
- `figura5.tif`: notch Butterworth. Corta frequencias pontuais fortes sem mexer no centro.
- `figura6.tif`: passa-alta Gaussiano. Destaca detalhes e bordas.
- `figura7.tif`: rejeita-faixa Butterworth. Corta uma faixa circular de frequencias.
- `figura8.tif`: notch Butterworth. Aqui a tentativa foi reduzir a regiao branca defeituosa mexendo nos picos do espectro.

Sobre o espectro filtrado:
O arquivo `figuraX_3_espectro_filtrado.png` nao e o filtro sozinho. Primeiro multiplico o espectro pelo filtro. Depois calculo a magnitude com log desse novo espectro. Entao ele mostra como ficou a frequencia depois da filtragem.

Extra:
Fiz usando a `figura1.tif`. Peguei a DFT centralizada, aumentei dois pontos simetricos no espectro e reconstruí a imagem. A ideia e mostrar que mexer em pontos no dominio da frequencia cria um ruido visivel no dominio espacial.

Arquivos do extra:
- `extra_1_original.png`
- `extra_2_espectro_com_ruido.png`
- `extra_3_reconstruida_com_ruido.png`

Como rodar:
```bash
../filtros/venv/bin/python main.py
```

Como testar:
```bash
../filtros/venv/bin/python test_filters.py
```

Saida:
- imagens em `outputs/`;
- zip final em `AT6_RodrigoJunior.zip`.
