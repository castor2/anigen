# AI 뮤직비디오(애니 OP) 제작 파이프라인 시장조사

> **목표**: 소스 영상(인터뷰·비하인드 대화)에서 대사를 추출 → 노래로 변환 → 애니메이션 뮤직비디오 생성  
> **레퍼런스**
>
> - 소스: [저희도 리센느입니다… (원본 콘텐츠, 28분)](https://www.youtube.com/watch?v=5JZ5biQ_hMI) — RESCENE(리센느) 멤버 인터뷰·비하인드 영상, 솔파스튜디오 제작
> - 결과물: [저희도 리센느입니다… | 애니메이션 오프닝 OP (3:28)](https://www.youtube.com/watch?v=bLH8mBYzGjE) — SENO 채널, **음악·영상 모두 AI 창작** 명시, 2026-06-22 공개

---

## 1. 레퍼런스 분석 요약


| 항목     | 소스 영상                     | 결과 MV                            |
| ------ | ------------------------- | -------------------------------- |
| 길이     | 28분 15초                   | 3분 28초                           |
| 형식     | 실사 인터뷰/비하인드               | 2D 애니 OP 스타일                     |
| 핵심 콘텐츠 | 멤버별 자연스러운 대화·멘트           | 대사를 가사화한 J-POP/애니 OP풍 곡 + 캐릭터 연출 |
| 화자     | 다수(원이, 제나, 미나미, 리브, 메이 등) | 캐릭터별 립싱크·퍼포먼스                    |
| IP     | RESCENE(실존 K-pop 그룹)      | 팬/패러디 AI 창작 (저작권 협의 문구 포함)       |


**핵심 인사이트**: 소스는 *긴 실사 대화*이고, 결과물은 *짧은 OP급 내러티브 MV*다. 따라서 파이프라인 중간에 **(a) 대사 선별·각색**, **(b) 가사·곡 구조화**, **(c) 캐릭터 일관성 있는 애니 클립 생성** 단계가 반드시 필요하다.

---

## 2. 전체 워크플로 (권장 7단계)

```
[0] 소스 확보          YouTube URL / 로컬 파일
        ↓
[1] 오디오 추출        yt-dlp, FFmpeg
        ↓
[2] 대사 전사          STT + 화자 분리
        ↓
[3] 대사 → 가사 각색   LLM + 수동 큐레이션
        ↓
[4] AI 노래 생성       Suno / Udio 등
        ↓
[5] 캐릭터·비주얼 설정  캐릭터 시트, 스타일 레퍼런스
        ↓
[6] 애니 클립 생성     Seedance / Kling / Atlabs 등
        ↓
[7] 편집·마스터링      CapCut / DaVinci Resolve
```

아래는 단계별 **상용 솔루션**과 **효율성 관점 추천**이다.

---

## 3. 단계별 상용 솔루션

### Step 0–1: 소스 확보 & 오디오 추출


| 도구                      | 유형         | 특징                             | 비용           |
| ----------------------- | ---------- | ------------------------------ | ------------ |
| **yt-dlp**              | CLI (오픈소스) | YouTube 등에서 영상·오디오 다운로드, 업계 표준 | 무료           |
| **FFmpeg**              | CLI (오픈소스) | 오디오 트랙 분리·포맷 변환                | 무료           |
| **4K Video Downloader** | 데스크톱       | GUI, 비개발자 친화                   | ~$15 일회 / 구독 |
| **Downie (macOS)**      | 데스크톱       | macOS 네이티브, 드래그앤드롭             | ~$20 일회      |


**효율 추천**: 개발·자동화 파이프라인 → **yt-dlp + FFmpeg**. 비개발자 1회 작업 → **Downie**.

> YouTube 자동 자막(CC)을 1차 초안으로 쓸 수 있으나, 한국어 인터뷰·잡담에서는 **STT 전사가 더 정확**한 경우가 많다.

---

### Step 2: 대사 전사 (STT + 화자 분리)

소스 영상은 **다화자·28분·한국어**이므로, 화자 분리(Speaker Diarization)와 한국어 정확도가 핵심이다.


| 도구                           | 한국어          | 화자 분리     | YouTube URL 직접     | 가격 (2026)             | 추천 용도               |
| ---------------------------- | ------------ | --------- | ------------------ | --------------------- | ------------------- |
| **Sonix**                    | ✅ 우수         | ✅ 자동      | ❌ (파일 업로드)         | $10/오디오 시간 (Standard) | **한국어 다화자 인터뷰 1순위** |
| **AssemblyAI**               | ✅            | ✅         | ❌ (API, yt-dlp 연동) | 사용량 기반 API            | **자동화 파이프라인·개발**    |
| **OpenAI Whisper API**       | ✅            | ❌ (별도 처리) | ❌                  | ~$0.003–0.006/분       | 저비용·단순 전사           |
| **Notta**                    | ✅ CJK 특화     | ✅         | ❌                  | ~$14/월                | Sonix 대안, UI 간편     |
| **NovaScribe / TurboScribe** | ✅            | ✅         | ❌                  | $2–20/월               | 저가 대량 처리            |
| **Descript**                 | ❌ Hangul 미지원 | —         | ❌                  | $16–35/월              | **한국어에는 부적합**       |
| **Otter.ai**                 | ❌            | —         | ❌                  | —                     | **한국어 미지원**         |


**효율 추천**

- **1회·수동 작업**: **Sonix** — 28분 ≈ $4.7, 화자 라벨·SRT 내보내기, 브라우저 편집기
- **제품화·배치 처리**: **yt-dlp → AssemblyAI API** (Node/Python SDK)
- **극저비용**: Whisper API + pyannote(화자 분리) 자체 조합

**출력물**: 타임스탬프·화자별 대사 텍스트 (예: `[원이] 저희도 리센느입니다…`)

---

### Step 3: 대사 → 가사 각색 (Lyric Adaptation)

28분 대화 전체를 그대로 넣을 수 없다. **OP급 3–4분**에 맞게 후크·코러스·캐릭터별 파트를 재구성해야 한다.


| 도구                        | 역할               | 특징                              | 가격                  |
| ------------------------- | ---------------- | ------------------------------- | ------------------- |
| **ChatGPT / Claude**      | LLM 각색           | 대사→가사 구조화, 운율·후크 제안, 캐릭터별 파트 분배 | $20–30/월 (Plus/Pro) |
| **SongPrompt**            | Suno 전용 프롬프트 DAW | 4단계 파이프라인, 섹션별 가사·태그 조립         | 유료 구독               |
| **CraftMusic AI**         | 가사 생성 + 곡        | AI Lyrics Generator, 후크·코러스 구조  | 무료 크레딧 + 유료         |
| **Muziko Story Mode**     | 스토리→곡            | 내러티브 입력 → 가사 자동 작성              | Pro ~$35/년          |
| **Ribbi Article-to-Song** | 텍스트→가사           | 기사/텍스트를 Suno용 가사로 변환            | Suno 엔진 연동          |


**효율 추천 워크플로**

1. Sonix 전사본을 **Claude/ChatGPT**에 입력
2. 프롬프트 예: *「다음 인터뷰 대사에서 애니 OP 가사를 작성. 3분 곡, verse-chorus-bridge, 캐릭터별 파트, 후크: '저희도 리센느입니다'」*
3. 출력 가사를 **SongPrompt** 또는 Suno Custom Lyrics에 붙여넣기
4. **수동 1–2회** 가사 다듬기 (필수 — AI만으로는 OP 리듬감 부족)

> 레퍼런스 MV 가사는 원본 멤버 멘트를 **직접 인용·패러프레이즈**한 형태다. 저작권·초상권 리스크를 고려해 **의미는 유지하되 표현은 각색**하는 것이 안전하다.

---

### Step 4: AI 노래 생성


| 도구                   | 보컬 품질         | 커스텀 가사          | 상업 이용           | 다운로드                        | 가격 (2026)        | 추천             |
| -------------------- | ------------- | --------------- | --------------- | --------------------------- | ---------------- | -------------- |
| **Suno**             | ★★★★★ (업계 1위) | ✅ Custom Lyrics | Pro $10/월~      | ✅ MP3/WAV                   | Free / $10 / $30 | **OP·보컬곡 1순위** |
| **Udio**             | ★★★★☆ (음질·믹스) | ✅               | Standard $10/월~ | ⚠️ 2025 UMG 합의 후 다운로드 제한 이슈 | Free / $10 / $30 | 음질·스템 분리       |
| **MakeSong AI**      | ★★★★          | ✅               | 유료 플랜           | ✅                           | 구독형              | Suno 대안 UI     |
| **ElevenLabs Music** | ★★★☆          | 제한적             | ✅               | ✅                           | API 과금           | BGM·짧은 큐       |


**효율 추천**: **Suno Pro ($10/월)**

- Custom Lyrics에 Step 3 가사 입력
- 스타일 프롬프트 예: `anime opening, J-pop, upbeat, female vocals, 140 BPM, orchestral rock, emotional chorus`
- 2–4 버전 생성 후 **90–150초** 구간 선별 (OP 길이)
- **상업 배포·YouTube 수익화** 시 반드시 유료 플랜(상업 라이선스) 사용

**Suno vs Udio (2026 요약)**


|           | Suno    | Udio             |
| --------- | ------- | ---------------- |
| 보컬·완곡     | 더 자연스러움 | 약간 뒤처짐           |
| 상업 이용 최저가 | $10/월   | $10/월 (Standard) |
| 파일 다운로드   | ✅       | ⚠️ 플랫폼 정책 변동 주의  |
| 애니 OP 적합도 | **높음**  | 중간               |


---

### Step 5: 캐릭터·비주얼 설정

애니 OP 품질의 **최대 난관**은 캐릭터 일관성이다. 클립마다 얼굴·의상이 바뀌면 MV로 인식되지 않는다.


| 도구                                  | 역할         | 특징                   | 가격           |
| ----------------------------------- | ---------- | -------------------- | ------------ |
| **Midjourney / GPT Image (DALL·E)** | 캐릭터 시트     | 정면·측면·3/4 각도 레퍼런스    | $10–20/월     |
| **Nano Banana Pro (Atlabs 내장)**     | 캐릭터 일관 이미지 | Atlabs 워크스페이스 통합     | Atlabs 구독 포함 |
| **Leonardo.ai**                     | 캐릭터 고정     | Character Reference  | $12–30/월     |
| **FacePass (Renoise)**              | 실사→AI 허용   | 실존 인물 likeness 클리어런스 | Renoise 크레딧  |


**효율 추천**

- **오리지널 캐릭터**: GPT Image / Midjourney로 **캐릭터 시트 4–6장** (정면, 측면, 전신, 표정)
- **실존 아티스트 기반**: FacePass 등 likeness 검수 후 레퍼런스 사용 (레퍼런스 MV는 RESCENE 멤버 — **저작권·초상권 주의**)
- 모든 후속 영상 프롬프트에 **동일 레퍼런스 이미지 @mention**

---

### Step 6: 애니메이션·뮤직비디오 클립 생성

#### A. 올인원 (Audio-first MV) — **초보·속도 우선**


| 도구            | 입력             | 립싱크      | 캐릭터 일관              | 애니 스타일               | 가격                     | 적합도                     |
| ------------- | -------------- | -------- | ------------------- | -------------------- | ---------------------- | ----------------------- |
| **Atlabs AI** | Suno URL / MP3 | ✅ (Pro+) | ✅ Character Casting | Anime, Kawai Anime 등 | Free / $15 / $29 / $59 | **★★★★★ (Suno→MV 원스톱)** |
| **Solmi AI**  | Suno/Udio URL  | ✅        | 중간                  | Narrative / Lyric    | Free / $10–30          | ★★★★☆ (빠른 소셜 MV)        |
| **Freebeat**  | 오디오 업로드        | ✅        | 중간                  | 댄스·리릭 템플릿            | $4.99/주~               | ★★★★ (템플릿 MV)           |


**Atlabs Music Video 워크플로** (2026)

1. Suno share URL 붙여넣기 → BPM·가사·무드 자동 분석
2. 90–150초 구간 트림
3. Visual Style: **Anime / Kawai Anime** 선택
4. 캐릭터 캐스팅 (AI 생성 또는 업로드)
5. Storyboard → Preview 25초 → Full Video (립싱크 포함)

**장점**: Seedance 2.0, Veo 3.1, Kling 등 100+ 모델 통합, 편집·자막·4K export  
**단점**: OP급 **연출 디테일**은 수동 파이프라인보다 낮을 수 있음

#### B. 클립 단위 고품질 — **애니 OP·시네마틱 우선**


| 도구                 | 강점                        | 립싱크   | 클립 길이  | 한국어 립싱크   | 가격         |
| ------------------ | ------------------------- | ----- | ------ | --------- | ---------- |
| **Seedance 2.0**   | **통합 오디오-비디오, 음소 단위 립싱크** | ★★★★★ | 4–15초  | ✅ (8+ 언어) | ~$15–167/월 |
| **Kling 3.0**      | **애니·스타일ized, 4K, 60초**   | ★★★★  | 최대 60초 | ✅ (5개 언어) | ~$10–66/월  |
| **Runway Gen-4.5** | 모션·카메라 컨트롤                | ★★★   | 5–10초  | 제한적       | $12–76/월   |
| **Google Veo 3.1** | 시네마틱 품질                   | ★★★★  | 8–10초  | ✅         | API/구독     |
| **Higgsfield**     | Seedance 2.0 호스팅 UI       | ★★★★★ | 4–15초  | ✅         | 크레딧        |


**고품질 수동 워크플로** (Seedance 2.0 + Suno — 2026 업계 표준)

1. Suno 곡을 **12–15초 세그먼트**로 분할 (Audacity / CapCut)
2. 캐릭터 시트 + 오디오 세그먼트 + 가사를 Seedance 2.0에 입력
3. 프롬프트에 **해당 구간 가사** 포함 → 입모양 정확도 향상
4. 클립 15–20개 생성 → CapCut / DaVinci에서 BPM·코러스에 맞게 컷

**모델 선택 가이드**


| 목적              | 1순위              | 2순위                   |
| --------------- | ---------------- | --------------------- |
| 한국어 보컬 립싱크      | **Seedance 2.0** | Kling 3.0 Omni        |
| 애니·스타일ized 장면   | **Kling 3.0**    | Atlabs (Anime preset) |
| 멀티샷 스토리보드       | Kling 3.0        | Seedance 2.0          |
| 원스톱 MV (편집 불필요) | **Atlabs**       | Solmi                 |


#### C. 기타 MV 전문 도구


| 도구                | 특징               | 가격        | OP 적합             |
| ----------------- | ---------------- | --------- | ----------------- |
| **Neural Frames** | 오디오 리액티브·추상 시네마틱 | $19–199/월 | △ (내러티브 OP에는 부적합) |
| **Kaiber**        | 스토리보드·스타일        | $5–99/월   | ○ (수동 편집 필요)      |
| **Plazmapunk**    | EDM 비주얼라이저       | 구독        | ✗                 |


---

### Step 7: 편집·마스터링·출력


| 도구                     | 역할                        | 가격                   | 추천             |
| ---------------------- | ------------------------- | -------------------- | -------------- |
| **CapCut**             | 컷 편집, 자막, 트랜지션, 9:16/16:9 | Free / Pro ~$10      | **속도·소셜 1순위**  |
| **DaVinci Resolve**    | 컬러·오디오 마스터                | Free / $295 (Studio) | 프로 품질          |
| **Adobe Premiere Pro** | Atlabs Plus에서 직접 export   | $23/월                | Atlabs 연동 시    |
| **Audacity**           | 오디오 세그먼트 분할               | Free                 | Seedance 파이프라인 |


**편집 체크리스트**

- [ ] 코러스(`저희도 리센느입니다`)에 클로즈업·타이틀 카드
- [ ] BPM에 맞춘 컷 (Atlabs는 자동, 수동은 마커 사용)
- [ ] OP 스타일: 0–10초 인트로, 10–40초 verse, 후크 반복
- [ ] 엔딩 크레딧·「制作」 스타일 타이포

---

## 4. 효율성별 추천 아키텍처

### 🥇 Tier 1 — 최소 도구·최단 시간 (1–3시간)

> **비개발자, 1편 빠르게 PoC**

```
yt-dlp/Downie → Sonix 전사 → ChatGPT 가사 → Suno Pro → Atlabs Pro (Suno URL)
→ CapCut 마무리
```


| 항목       | 선택                  |
| -------- | ------------------- |
| 전사       | Sonix               |
| 가사       | ChatGPT + 수동        |
| 음악       | Suno Pro ($10)      |
| 영상       | Atlabs Pro ($29)    |
| **월 비용** | **~$39 + 전사 ~$5/편** |


**장점**: 도구 4개, 편집 최소  
**단점**: OP급 연출·캐릭터 디테일 한계

---

### 🥈 Tier 2 — 품질·제어 균형 (4–8시간)

> **레퍼런스 MV(SENO)에 근접한 품질**

```
yt-dlp → Sonix → Claude 가사/SongPrompt → Suno Pro
→ GPT Image 캐릭터 시트 → Seedance 2.0 (15초×N) → CapCut/DaVinci
```


| 항목       | 선택                               |
| -------- | -------------------------------- |
| 전사       | Sonix                            |
| 가사       | Claude + SongPrompt              |
| 음악       | Suno Pro                         |
| 캐릭터      | GPT Image / Midjourney           |
| 영상       | Seedance 2.0 (Higgsfield/fal.ai) |
| **월 비용** | **~$50–80**                      |


**장점**: 립싱크·캐릭터 일관성 최고  
**단점**: 클립별 수동 생성·편집

---

### 🥉 Tier 3 — 제품화·자동화 (개발)

> **anigen 프로젝트 목표에 부합**

```
YouTube URL → [백엔드]
  ├─ yt-dlp (오디오)
  ├─ AssemblyAI (전사 + diarization)
  ├─ LLM API (가사 각색)
  ├─ Suno API (또는 사용자 업로드)
  └─ Atlabs API / Seedance API (클립 배치)
→ FFmpeg concat → S3/CDN
```


| 컴포넌트    | 추천                                |
| ------- | --------------------------------- |
| STT     | AssemblyAI                        |
| LLM     | Claude API / OpenAI               |
| Music   | Suno (수동) 또는 ElevenLabs Music API |
| Video   | fal.ai (Seedance/Kling API)       |
| 오케스트레이션 | Temporal / Celery / n8n           |


**장점**: 재현 가능, 배치 처리  
**단점**: 초기 개발 비용, API 통합 복잡도

---

## 5. 비용 시뮬레이션 (1편 OP MV 기준)


| Tier   | 도구 비용  | 1편 추가 비용                  | 총 (1편)      | 소요 시간         |
| ------ | ------ | ------------------------- | ----------- | ------------- |
| Tier 1 | $39/월  | ~$5 (Sonix 28분)           | **~$44**    | 1–3h          |
| Tier 2 | $60/월  | ~$5 + ~$20 (Seedance 크레딧) | **~$85**    | 4–8h          |
| Tier 3 | API 종량 | ~$10–30 (STT+LLM+Video)   | **~$10–30** | 30m (자동) + 개발 |


---

## 6. 한국어·IP 특수 고려사항

### 한국어

- STT: **Descript·Otter는 한국어 미지원** → Sonix / Notta / AssemblyAI
- 립싱크: **Seedance 2.0**이 한국어 음소 단위 동기화에 유리 (2026 기준)
- 가사: LLM 각색 시 **한국어 OP 운율**(받침·어절 수) 명시

### 저작권·초상권

- 레퍼런스 MV는 RESCENE 멤버 실제 멘트·이름 사용 → **팬 창작 + AI** 영역
- 상업 배포 시: (1) 가사 각색, (2) 캐릭터는 **실사와 구별되는 2D 오리지널**, (3) 원 IP holder 협의
- Suno·Atlabs **유료 플랜 상업 라이선스** 필수

### 품질 병목 (우선순위)

1. **캐릭터 일관성** — 캐릭터 시트 + 매 클립 동일 레퍼런스
2. **립싱크** — Seedance 2.0 + 가사 프롬프트 + 15초 단위
3. **가사·곡 구조** — 28분→3분 압축·후크 설계
4. **전사 정확도** — 다화자 환경에서 Sonix/AssemblyAI

---

## 7. 도구 비교 매트릭스 (한눈에)


| 단계     | 1순위 (효율)    | 1순위 (품질)            | 1순위 (자동화)  |
| ------ | ----------- | ------------------- | ---------- |
| 오디오 추출 | yt-dlp      | yt-dlp              | yt-dlp     |
| 전사     | Sonix       | Sonix               | AssemblyAI |
| 가사 각색  | Claude + 수동 | SongPrompt + Claude | Claude API |
| 노래     | Suno Pro    | Suno Pro            | Suno (수동)  |
| 캐릭터    | GPT Image   | Midjourney          | 내부 에셋 DB   |
| 영상     | Atlabs      | Seedance 2.0        | fal.ai API |
| 편집     | CapCut      | DaVinci Resolve     | FFmpeg     |


---

## 8. 결론 및 anigen 프로젝트 제안

**레퍼런스와 유사한 MV를 만드는 최적 경로**

1. **PoC (1주)**: Tier 1로 end-to-end 검증 — Sonix → Suno → Atlabs
2. **품질 고도화 (2–4주)**: Tier 2 — Seedance 2.0 수동 파이프라인으로 OP 품질 목표
3. **제품화 (anigen)**: Tier 3 — AssemblyAI + LLM + Suno + Seedance API 오케스트레이션

**핵심 상용 스택 (2026년 6월 기준)**


| 역할       | 추천 솔루션                               |
| -------- | ------------------------------------ |
| 대사 추출    | **Sonix** (수동) / **AssemblyAI** (자동) |
| 가사·각색    | **Claude** + **SongPrompt**          |
| 노래       | **Suno Pro**                         |
| MV (빠른)  | **Atlabs Pro**                       |
| MV (고품질) | **Seedance 2.0** + **CapCut**        |
| 캐릭터      | **GPT Image** 캐릭터 시트                 |


Atlabs는 *「Suno URL 넣으면 10분 안에 MV」*에 최적이고, Seedance 2.0 파이프라인은 *「SENO 채널급 OP 연출」*에 더 가깝다. anigen은 두 경로를 **「빠른 모드 / 고품질 모드」**로 분기하는 것이 사용자 가치가 크다.

---

## 9. 참고 링크

- [Atlabs — Suno Music Video Generator](https://www.atlabs.ai/use-cases/suno-music-video-generator/)
- [Atlabs — Anime MV Guide (Suno+Atlabs)](https://www.atlabs.ai/blog/how-to-create-an-anime-music-video-in-2026-a-suno-atlabs-guide)
- [Solmi — Best AI Music Video Generator 2026](https://solmi.ai/best-ai-music-video-generator)
- [Seedance 2.0 vs Kling 3.0 (fal.ai)](https://fal.ai/learn/tools/seedance-2-0-vs-kling-3-0)
- [Suno vs Udio 2026 (Chartlex)](https://www.chartlex.com/blog/marketing/suno-vs-udio-2026)
- [Sonix — Korean Transcription](https://sonix.ai/languages/transcribe-korean-audio)
- [AssemblyAI — YouTube Transcription Guide](https://www.assemblyai.com/blog/transcribe-youtube-nodejs)
- [SongPrompt — Suno Prompt DAW](https://songprompt.app/)
- [Renoise — AI Music Video Guide (Seedance)](https://renoise.ai/guides/ai-music-video)

---

*조사 기준일: 2026-06-27. AI 영상·음악 도구의 가격·정책·모델명은 변동이 잦으므로 구매·배포 전 공식 사이트에서 재확인할 것.*