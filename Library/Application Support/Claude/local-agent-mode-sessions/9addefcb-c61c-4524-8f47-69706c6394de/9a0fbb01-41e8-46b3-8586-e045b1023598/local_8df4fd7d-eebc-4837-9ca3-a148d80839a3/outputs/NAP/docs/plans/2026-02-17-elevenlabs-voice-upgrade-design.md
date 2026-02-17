# ElevenLabs Voice Upgrade Design

**Date:** 2026-02-17
**Author:** Claude + User
**Status:** Approved

## Problem Statement

NAP's current voice (using ElevenLabs `eleven_monolingual_v1` model) sounds robotic, monotone, and has noticeable latency. Users perceive the voice as "computer-like" and responses feel delayed.

## Goals

1. Reduce voice generation latency by 2-3x
2. Improve naturalness and prosody (less robotic, more expressive)
3. Maintain the same voice character (Rachel - voice ID: 21m00Tcm4TlvDq8ikWAM)
4. Keep implementation simple (no breaking changes)

## Solution: Quick Model Upgrade (Approach 1)

### Overview

Replace the outdated `eleven_monolingual_v1` model with `eleven_turbo_v2_5` and optimize voice settings for naturalness and speed.

### Architecture

**Scope:** Minimal changes to `speak()` function in `nap.py` (lines 114-157)

**Components affected:**
- Text-to-speech payload construction (lines 127-134)

**Components unchanged:**
- Wake word detection
- Speech-to-text
- Command processing
- Audio playback logic
- Error handling structure

### Implementation Details

#### Code Changes

**File:** `nap.py` lines 127-134

**Before:**
```python
payload = {
    "text": text,
    "model_id": "eleven_monolingual_v1",
    "voice_settings": {
        "stability": 0.5,
        "similarity_boost": 0.75
    }
}
```

**After:**
```python
payload = {
    "text": text,
    "model_id": "eleven_turbo_v2_5",
    "voice_settings": {
        "stability": 0.4,
        "similarity_boost": 0.8,
        "style": 0.3,
        "use_speaker_boost": True
    }
}
```

#### Parameter Rationale

| Parameter | Old | New | Reason |
|-----------|-----|-----|--------|
| `model_id` | `eleven_monolingual_v1` | `eleven_turbo_v2_5` | 2-3x faster, better quality, modern architecture |
| `stability` | 0.5 | 0.4 | More expressive, less monotone |
| `similarity_boost` | 0.75 | 0.8 | Maintains Rachel's voice character more strongly |
| `style` | N/A | 0.3 | Adds natural prosody and emotion (v2 feature) |
| `use_speaker_boost` | N/A | `True` | Enhances voice clarity (v2 feature) |

### Expected Improvements

1. **Speed:** ~500ms generation time (down from ~1.5s) = 2-3x faster
2. **Naturalness:** Better intonation, pacing, and emotional expression
3. **Quality:** Less robotic/monotone sound
4. **Clarity:** Improved voice presence with speaker boost

### Error Handling & Rollback

#### Existing Error Handling

The current implementation (lines 136-156) already handles:
- API connection errors
- HTTP error codes (non-200 responses)
- Network timeouts (30s)
- Audio playback failures

These remain unchanged and will catch any v2 model issues.

#### Rollback Strategy

If the new model has issues:
1. Change line 129: `"eleven_turbo_v2_5"` → `"eleven_monolingual_v1"`
2. Remove lines for `style` and `use_speaker_boost`
3. Revert stability and similarity_boost values

Zero other changes needed.

#### Edge Cases

| Case | Handling |
|------|----------|
| Invalid model ID | API returns 400 → caught by status code check |
| Rate limits exceeded | Same behavior as current (API returns 429) |
| Network issues | Caught by timeout and exception handling |
| Incompatible API key | API returns clear error (unlikely - all keys support v2) |

### Testing & Verification

#### Pre-deployment Test

Run existing API tester:
```bash
python test_nap_apis.py
```
Confirms ElevenLabs connection works.

#### Post-deployment Verification

1. **Quick test:** Run NAP and trigger any voice response
   - Verify: Faster response time
   - Verify: More natural sound
   - Verify: No console errors

2. **Success criteria:**
   - ✓ NAP starts without errors
   - ✓ Voice responses are noticeably faster
   - ✓ Voice sounds more natural/expressive
   - ✓ No new errors in logs

#### Comparison Method

Listen to a voice response before and after the change. The difference should be immediately noticeable in both speed and naturalness.

### Dependencies

**No new dependencies required.**

Uses existing:
- `requests` library
- ElevenLabs REST API endpoint (same as before)
- Existing audio playback system (afplay/mpg123)

### API Key Requirements

**No new API key needed.** Existing ElevenLabs API key works across all models (v1, v2, turbo, flash). The only difference between tiers (free vs paid) is rate limits, not model access.

### Timeline

**Implementation time:** ~2 minutes (change 4 lines of code)
**Testing time:** ~3 minutes (run NAP, verify voice)
**Total:** ~5 minutes

### Future Enhancements (Out of Scope)

If further latency reduction is needed:
1. **WebSocket streaming:** Start audio playback during generation (~200-400ms to first audio)
2. **eleven_flash_v2_5:** Fastest model (trades slight quality for speed)
3. **Caching:** Pre-generate common responses

These are not included in this design to keep implementation simple.

### Alternatives Considered

1. **Full WebSocket streaming** - Rejected: Too complex for initial improvement
2. **eleven_flash_v2_5** - Rejected: Slightly lower quality, turbo_v2_5 is better balance
3. **Different voice character** - Rejected: User wants to keep Rachel

## Approval

Design approved by user on 2026-02-17.

Ready for implementation planning.
