# Third-Party Notices & Model Attribution

We release this repository's source code under the MIT License (`LICENSE`). The project depends on these third-party models and open-source libraries, each governed by its own license:

1. **Kyutai Mimi (`kyutai/mimi`)**
   - Author: Kyutai Labs
   - License: Creative Commons Attribution 4.0 International (CC-BY-4.0)
   - License URL: https://creativecommons.org/licenses/by/4.0/
   - Source: https://huggingface.co/kyutai/mimi
   - Attribution & Usage: CC-BY-4.0 permits commercial use with attribution to Kyutai. The backend downloads unmodified weights at runtime from Hugging Face Hub, slices the output RVQ codebooks (4, 6, or 8 quantizers), and packs tokens into 11-bit frames during inference.

2. **Hugging Face `transformers` & `huggingface_hub`**
   - License: Apache-2.0

3. **PyTorch**
   - License: BSD-3-Clause

4. **FastAPI, Uvicorn, Pydantic**
   - Licenses: MIT / BSD-3-Clause

5. **NumPy, SciPy, soundfile (`libsndfile`), Pillow**
   - Licenses: BSD-3-Clause / LGPL-2.1 (`libsndfile`) / MIT-CMU (`Pillow`)

6. **FFmpeg / libopus**
   - The backend invokes your local `ffmpeg` binary as a CLI subprocess for audio decoding and Opus/G.711 baseline encoding. This repository does not link or bundle FFmpeg.

7. **React, Vite, TypeScript, Lucide Icons**
   - Licenses: MIT / Apache-2.0 / ISC

8. **AISHELL-3 Speech Sample (`docs/assets/sdk_aishell3_zh_*.wav`)**
   - Authors: Yao Shi, Hui Bu, Xin Xu, Shaoji Zhang, Ming Li (Beijing Shell Shell Technology Co., Ltd.)
   - Source: AISHELL-3 Multi-Speaker Mandarin Speech Corpus (`SSB0671`, validation split), https://www.openslr.org/93/
   - License: Apache-2.0

9. **LibriTTS-R Speech Sample (`docs/assets/sdk_libritts_en_*.wav`)**
   - Authors: Yuma Koizumi, Heiga Zen, Shigeki Karita, Yifan Ding, Kohei Yatabe, Nobuyuki Morioka, Michiel Bacchiani, Yu Zhang, Wei Han, Ankur Bapna
   - Source: LibriTTS-R (`dev.clean`, speaker `84`), https://www.openslr.org/141/
   - License: Creative Commons Attribution 4.0 International (CC-BY-4.0), https://creativecommons.org/licenses/by/4.0/
