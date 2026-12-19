# Video Learning Architecture

## 1. Objective

Build a trading-course learning system that can ingest owner-provided course files and permitted video URLs, understand speech and on-screen trading material, create a searchable course memory, extract structured trading concepts, and generate evidence-linked strategy hypotheses.

This is the first product milestone. Broker execution is out of scope for this milestone.

## 2. Non-negotiable design requirements

1. **Audio + visual understanding:** Never treat transcript-only processing as sufficient for chart-based lessons.
2. **Timestamp grounding:** Every claim, concept, extracted rule and answer must cite a video timestamp and the evidence segment/frame.
3. **No invented chart values:** If price, timeframe, indicator value or candle relationship cannot be read confidently, store it as unknown and request review.
4. **Instructor claim vs verified fact:** Store course statements as claims, not truth. Market testing is a separate workflow.
5. **Human correction:** The owner can correct transcripts, labels, chart interpretations and rule definitions. Corrections become versioned annotations.
6. **Reprocessing:** Model or prompt upgrades must allow a lesson to be reprocessed without destroying prior outputs.
7. **Rights-aware ingestion:** Accept user-owned uploads and video sources the user is authorized to process. Do not bypass DRM, paywalls, private access controls or platform restrictions.
8. **No direct live trading:** Extracted concepts cannot place orders. They must pass formal research, backtest, out-of-sample, paper and risk gates.

## 3. User workflow

1. Create a course.
2. Add lessons by uploading MP4/MOV/MKV/WebM files or supplying a permitted URL.
3. Enter course metadata: instructor, topic, language, market, instruments and course/module order.
4. Ingestion runs asynchronously and shows progress.
5. The user opens a synchronized lesson viewer: video, transcript, extracted frames and notes.
6. The user asks questions across one lesson, a course or the entire library.
7. The system produces concepts and candidate rules with evidence links.
8. The user reviews, edits, approves or rejects each extracted concept.
9. Approved concepts can be sent to the Strategy Research workspace as hypotheses, never directly to live execution.

## 4. Processing pipeline

### Stage A — Source registration

- Record source URL or uploaded object reference, filename, MIME type, size, duration, checksum, language if known, ownership/permission declaration and ingestion status.
- Deduplicate by content checksum.
- Store media in object storage; store metadata and derived artifacts in PostgreSQL.
- Use a job queue so long videos do not block API requests.

### Stage B — Media preparation

- Probe media metadata with FFprobe.
- Extract audio to a normalized format.
- Detect scene changes with PySceneDetect.
- Sample additional frames at configurable intervals and around detected scene changes.
- Preserve original timestamps and account for variable frame rate.
- Generate low-resolution preview assets and selected high-resolution evidence frames.

### Stage C — Speech understanding

- Run faster-whisper (or a replaceable ASR provider).
- Preserve segment timestamps, language, confidence and available word timestamps.
- Optionally perform speaker diarization as a separate replaceable capability.
- Keep raw transcript and normalized transcript separately.
- Add a trading vocabulary correction layer for terms such as liquidity sweep, fair value gap, order block, VWAP, delta, open interest, stop loss and instrument symbols. Never silently replace uncertain words.

### Stage D — On-screen understanding

- Run OCR on selected frames to capture visible text, prices, timeframes, indicator labels and chart annotations.
- Use a vision-language model to describe relevant frames and identify visible chart elements.
- Detect likely chart regions, drawing tools, order panels, option chains and footprint/DOM panels.
- Link each observation to the frame timestamp and image asset.
- Treat model interpretations as observations with confidence, not ground truth.

### Stage E — Temporal alignment

Create synchronized segments combining:
- Transcript interval.
- Scene/frame interval.
- OCR output.
- Visual description.
- Instructor action or demonstration, if detectable.
- Topic labels.

Keep overlapping segments when a concept spans multiple scenes. Never flatten a full lesson into one untraceable summary.

### Stage F — Course knowledge extraction

Extract structured records such as:
- Concept definitions.
- Market assumptions.
- Setup conditions.
- Entry triggers.
- Stop/invalidation conditions.
- Exit/target logic.
- Timeframe dependencies.
- Instrument/market applicability.
- Risk and position-sizing statements.
- Examples and counterexamples.
- Exceptions and caveats.
- Prerequisites and related concepts.

Each extracted item must include evidence references, confidence, extraction version and review status.

### Stage G — Retrieval and tutor

Support questions such as:
- "Explain the instructor's liquidity sweep setup."
- "At what timestamp does the instructor explain FVG invalidation?"
- "Compare the two lessons' definitions of a valid order block."
- "Show the chart frames where the entry is demonstrated."
- "What rules did this course teach for NIFTY options?"

Answers must cite lesson, timestamp and evidence. If evidence is missing or contradictory, say so.

### Stage H — Strategy hypothesis generation

Convert reviewed concepts into a draft strategy specification:
- Market and instruments.
- Timeframes.
- Required data fields.
- Regime assumptions.
- Setup conditions.
- Entry conditions.
- Invalidation/stop conditions.
- Exit/target rules.
- Position sizing proposal (not approved risk).
- Fees, slippage and liquidity assumptions.
- Source evidence.
- Unknowns and ambiguities.
- Testable hypothesis.

A strategy hypothesis is not an executable strategy until deterministic rules are complete and reviewed.

## 5. Trading-specific visual evidence

A critical feature is chart understanding. For every relevant chart segment, the system should preserve:
- Full frame.
- Cropped chart region.
- Visible symbol and timeframe when readable.
- Visible price scale and time scale when readable.
- Candle/indicator/drawing descriptions.
- Transcript aligned to the same time.
- Instructor's verbal explanation.

The system must not infer exact candle OHLC values from a compressed screenshot. If exact values are needed, it must request chart data or label them unavailable.

## 6. Suggested service boundaries

- `video-api`: course and lesson CRUD, upload registration, processing status.
- `media-worker`: FFprobe, FFmpeg, audio extraction, frame sampling.
- `transcription-worker`: ASR and transcript normalization.
- `vision-worker`: OCR, scene/frame analysis and visual descriptions.
- `alignment-worker`: transcript/frame temporal alignment.
- `knowledge-worker`: concept extraction, relationships and embeddings.
- `retrieval-api`: evidence-grounded course Q&A.
- `review-api`: human correction and approval workflow.

These may initially run in one deployable backend with separate modules and worker queues. Split into separate services only when operationally justified.

## 7. Initial data model

Core entities:

- `courses`: title, instructor, topic, language, owner, metadata.
- `lessons`: course_id, source, checksum, duration, media status.
- `media_assets`: original media and derived audio/frame assets.
- `transcript_segments`: lesson_id, start_ms, end_ms, text, confidence, speaker.
- `scenes`: lesson_id, start_ms, end_ms, keyframe asset.
- `frame_observations`: timestamp, OCR text, visual description, confidence.
- `aligned_segments`: transcript/frame/scene references.
- `concepts`: normalized concept name, definition, market applicability.
- `concept_evidence`: concept_id, lesson_id, timestamp range, transcript/frame refs.
- `rule_candidates`: structured conditions, unknowns, confidence, review status.
- `knowledge_edges`: prerequisite, supports, contradicts, refines, example_of.
- `review_annotations`: user corrections, reviewer, version and timestamp.
- `processing_jobs`: stage, status, retries, errors and progress.
- `model_runs`: provider/model/version, prompt version, parameters and output references.

All timestamps should use integer milliseconds internally. Store source video timestamps, not timestamps from a transcoded derivative unless a verified offset map exists.

## 8. API outline

- `POST /api/v1/courses`
- `POST /api/v1/lessons/upload-url`
- `POST /api/v1/lessons/from-url`
- `GET /api/v1/lessons/{lesson_id}`
- `POST /api/v1/lessons/{lesson_id}/process`
- `GET /api/v1/lessons/{lesson_id}/timeline`
- `GET /api/v1/lessons/{lesson_id}/transcript`
- `GET /api/v1/lessons/{lesson_id}/evidence`
- `POST /api/v1/lessons/{lesson_id}/ask`
- `GET /api/v1/courses/{course_id}/concepts`
- `POST /api/v1/rule-candidates/{candidate_id}/review`
- `POST /api/v1/rule-candidates/{candidate_id}/create-hypothesis`

Use authenticated access, upload size limits, MIME validation, malware scanning where available, signed object URLs, idempotent job submission and rate limits.

## 9. Candidate open-source building blocks

Use these as components, not as an instruction to copy entire repositories:

| Component | Proposed use | Repository / license note |
|---|---|---|
| yt-dlp | Optional metadata/media retrieval for permitted public URLs | https://github.com/yt-dlp/yt-dlp — Unlicense; platform terms and content rights still apply |
| faster-whisper | Audio transcription | https://github.com/SYSTRAN/faster-whisper — MIT |
| PySceneDetect | Scene boundary and keyframe selection | https://github.com/Breakthrough/PySceneDetect — BSD-3-Clause |
| EasyOCR | OCR for chart labels and slide text | https://github.com/JaidedAI/EasyOCR — Apache-2.0 |
| VideoRAG | Architecture reference for long-video, multimodal retrieval and cross-video knowledge | https://github.com/HKUDS/VideoRAG — review its dual license and model restrictions; do not import its implementation or ImageBind dependency blindly |
| AyhamJo7/VideoRAG | Reference implementation for timestamped multimodal video retrieval | https://github.com/AyhamJo7/VideoRAG — MIT repository license; review all model and dependency licenses separately |

Do not add all dependencies at once. Prototype the pipeline and benchmark cost, accuracy, latency and memory on representative trading lessons first.

## 10. License and model governance

Maintain a third-party notices file with repository URL, pinned version/commit, license identifier, modifications and model-weight terms. A permissive code license does not automatically grant commercial rights to model weights, datasets or downloaded media. VideoRAG's repository includes a dual-license notice and identifies non-commercial restrictions associated with ImageBind; avoid that model in a commercial product unless rights are separately obtained.

## 11. Acceptance tests for milestone 1

A lesson is considered successfully processed only when:
1. Media metadata and checksum are stored.
2. Transcript segments include valid timestamps.
3. Scene/keyframe timeline is generated.
4. OCR and visual observations are linked to frame timestamps.
5. Aligned segments can be browsed in the UI.
6. A question returns evidence with clickable timestamps.
7. A concept extraction returns structured rules plus evidence.
8. Uncertain values are marked unknown.
9. User corrections are versioned and survive reprocessing.
10. No extracted rule can trigger a broker order.

## 12. First demo

Use one course lesson (10–30 minutes) that contains both instructor speech and visible chart demonstrations.

Demo flow:
1. Upload the lesson.
2. Process audio and video.
3. Open synchronized transcript and frames.
4. Ask a question about a setup.
5. Jump to the cited timestamp.
6. Extract a candidate trading rule.
7. Correct one field manually.
8. Save the reviewed concept to the course knowledge library.

Success means the system can accurately explain what was taught, show exactly where it was taught, and preserve the chart evidence—not that it can already trade profitably.
