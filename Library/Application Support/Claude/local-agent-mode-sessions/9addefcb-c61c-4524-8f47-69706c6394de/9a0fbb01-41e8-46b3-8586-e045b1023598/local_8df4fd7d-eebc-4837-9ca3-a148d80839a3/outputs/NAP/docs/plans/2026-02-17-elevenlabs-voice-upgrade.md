# ElevenLabs Voice Upgrade Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Upgrade NAP's text-to-speech from ElevenLabs v1 model to turbo v2.5 for 2-3x faster, more natural-sounding voice responses.

**Architecture:** Single-file modification to `nap.py` speak() function. Update model ID and voice settings in the ElevenLabs API payload. No dependency changes, no breaking changes.

**Tech Stack:** Python 3, ElevenLabs REST API, existing NAP voice assistant infrastructure

---

## Task 1: Pre-Implementation Verification

**Purpose:** Establish baseline and ensure current implementation works before making changes.

**Files:**
- Read: `nap.py:114-157` (current speak() function)
- Test: API connection

### Step 1: Verify current API connection

Run the existing API test to ensure ElevenLabs is working:

```bash
python test_nap_apis.py
```

**Expected output:**
```
TEST 1: ElevenLabs API
  ✓ Connected! User: [username]
  ✓ Plan: [tier]
  ✓ Characters remaining: [count]/[limit]
```

If this fails, stop and fix API key issues before proceeding.

### Step 2: Document current voice settings

Read the current implementation:

```bash
grep -A 10 "model_id" nap.py
```

**Expected output:** Should show `eleven_monolingual_v1` and current settings.

### Step 3: Test current voice (optional but recommended)

Run NAP briefly to hear current voice quality:

```bash
python nap.py
```

Say the wake word, then: "What time is it?"

**Expected:** Voice responds but sounds somewhat robotic/monotone with noticeable delay.

Press Ctrl+C to stop NAP after testing.

---

## Task 2: Implement Voice Model Upgrade

**Purpose:** Update the speak() function to use the new turbo v2.5 model with optimized settings.

**Files:**
- Modify: `nap.py:127-134` (payload construction)

### Step 1: Locate the payload construction

Open `nap.py` and find lines 127-134 in the `speak()` function. Current code:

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

### Step 2: Update model ID

Change line 129:

**Before:**
```python
"model_id": "eleven_monolingual_v1",
```

**After:**
```python
"model_id": "eleven_turbo_v2_5",
```

### Step 3: Update voice settings

Replace the `voice_settings` dict (lines 130-133) with optimized v2 settings:

**Before:**
```python
"voice_settings": {
    "stability": 0.5,
    "similarity_boost": 0.75
}
```

**After:**
```python
"voice_settings": {
    "stability": 0.4,
    "similarity_boost": 0.8,
    "style": 0.3,
    "use_speaker_boost": True
}
```

### Step 4: Verify the complete updated payload

After changes, lines 127-137 should look like:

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

**Parameter meanings:**
- `model_id: "eleven_turbo_v2_5"` - Latest fast, high-quality model
- `stability: 0.4` - More expressive, less monotone (down from 0.5)
- `similarity_boost: 0.8` - Stronger voice character adherence (up from 0.75)
- `style: 0.3` - Natural prosody and emotion (new v2 feature)
- `use_speaker_boost: True` - Enhanced clarity (new v2 feature)

### Step 5: Save the file

Save `nap.py` with the changes.

---

## Task 3: Test and Verify Improvements

**Purpose:** Confirm the upgrade works and delivers expected improvements in speed and naturalness.

**Files:**
- Run: `test_nap_apis.py`
- Run: `nap.py`

### Step 1: Verify API connectivity with new model

Run the API test again to ensure connection still works:

```bash
python test_nap_apis.py
```

**Expected output:** Same as before - ElevenLabs should still connect successfully.

If this fails with an error about the model, check:
- API key is valid
- Model name is spelled correctly: `eleven_turbo_v2_5`

### Step 2: Test voice quality and speed

Run NAP with the upgraded voice:

```bash
python nap.py
```

**Test commands:**
1. Say wake word: "computer"
2. Say: "What time is it?"
3. Say wake word again: "computer"
4. Say: "Read my emails"
5. Say wake word again: "computer"
6. Say: "Hello"

**Expected results:**
- ✓ Voice starts speaking **noticeably faster** (~0.5s vs ~1.5s)
- ✓ Voice sounds **more natural and expressive** (less robotic)
- ✓ Intonation and pacing are improved
- ✓ No errors in console output
- ✓ No audio playback issues

### Step 3: Verify no regressions

Check console output for:
- ✓ No HTTP error codes (should see 200 responses)
- ✓ No timeout errors
- ✓ No audio playback failures
- ✓ All existing commands still work

Press Ctrl+C to stop NAP.

### Step 4: Document improvements

**Success criteria checklist:**
- [ ] API connection works
- [ ] Voice responses are 2-3x faster
- [ ] Voice sounds more natural/expressive
- [ ] No new errors or issues
- [ ] All existing features work

If all criteria pass, proceed to commit. If any fail, debug before committing.

---

## Task 4: Commit Changes

**Purpose:** Save the working upgrade to version control.

**Files:**
- Modified: `nap.py`

### Step 1: Check git status

```bash
git status
```

**Expected:** Shows `nap.py` as modified.

### Step 2: Review the diff

```bash
git diff nap.py
```

**Expected:** Should show only the model_id and voice_settings changes (8-10 lines).

### Step 3: Stage the changes

```bash
git add nap.py
```

### Step 4: Commit with descriptive message

```bash
git commit -m "$(cat <<'EOF'
feat: upgrade ElevenLabs to turbo v2.5 for faster, more natural voice

- Replace eleven_monolingual_v1 with eleven_turbo_v2_5
- Optimize voice settings: stability 0.4, similarity_boost 0.8
- Add v2 features: style 0.3, use_speaker_boost true
- Results: 2-3x faster generation, more expressive prosody

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

### Step 5: Verify commit

```bash
git log -1 --stat
```

**Expected:** Shows the commit with `nap.py | 8 +++++---` or similar.

---

## Task 5: Update Documentation (Optional)

**Purpose:** Document the voice settings for future reference.

**Files:**
- Create/Update: `docs/voice-settings.md` (optional)

### Step 1: Create voice settings documentation

If you want to document the settings for future tuning:

```bash
cat > docs/voice-settings.md <<'EOF'
# NAP Voice Settings

## Current Configuration (2026-02-17)

**Model:** `eleven_turbo_v2_5`
**Voice:** Rachel (ID: 21m00Tcm4TlvDq8ikWAM)

### Settings
- **Stability:** 0.4 (more expressive, less monotone)
- **Similarity Boost:** 0.8 (strong voice character adherence)
- **Style:** 0.3 (natural prosody and emotion)
- **Speaker Boost:** True (enhanced clarity)

### Performance
- Generation time: ~500ms (down from ~1.5s)
- Quality: More natural, less robotic
- Latency: 2-3x improvement over v1

## Future Tuning Guide

### Stability (0.0 - 1.0)
- Lower = more expressive, more variation
- Higher = more consistent, more stable
- Current: 0.4 (balanced, slightly expressive)

### Similarity Boost (0.0 - 1.0)
- Lower = more creative interpretation
- Higher = closer to original voice
- Current: 0.8 (strong character preservation)

### Style (0.0 - 1.0)
- Controls prosody and emotional expression
- Current: 0.3 (moderate natural expression)

### Speaker Boost (Boolean)
- Enhances voice clarity and presence
- Current: True (enabled)

## Alternative Models

- `eleven_flash_v2_5` - Ultra-fast, slight quality trade-off
- `eleven_multilingual_v2` - Best quality, slower
- `eleven_turbo_v2` - Older turbo, still fast

## Rollback

To revert to v1:
1. Change model_id to `eleven_monolingual_v1`
2. Remove `style` and `use_speaker_boost`
3. Set stability to 0.5, similarity_boost to 0.75
EOF
```

### Step 2: Commit documentation (if created)

```bash
git add docs/voice-settings.md
git commit -m "docs: add voice settings reference guide"
```

---

## Rollback Procedure

If the upgrade causes issues:

### Quick Rollback

Edit `nap.py` lines 127-134 back to:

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

Save and test. Then commit:

```bash
git add nap.py
git commit -m "revert: rollback to eleven_monolingual_v1 due to [issue]"
```

### Git Revert

Or use git to revert the commit:

```bash
git revert HEAD
```

---

## Success Criteria

Implementation is complete when:

- ✅ Code changes made to `nap.py` (model_id and voice_settings)
- ✅ API test passes (`test_nap_apis.py`)
- ✅ Voice responses are 2-3x faster
- ✅ Voice sounds more natural and expressive
- ✅ No errors or regressions
- ✅ Changes committed to git

**Estimated total time:** 5-10 minutes

---

## Notes

- **No new dependencies** - Uses existing requests library
- **No API key changes** - Existing key works with v2 models
- **No breaking changes** - Drop-in replacement for existing speak() function
- **Easy rollback** - Single file change can be reverted instantly

## References

- Design document: `docs/plans/2026-02-17-elevenlabs-voice-upgrade-design.md`
- ElevenLabs API docs: https://elevenlabs.io/docs/api-reference/text-to-speech
- Voice settings guide: https://elevenlabs.io/docs/speech-synthesis/voice-settings
