import { expect, test } from '@playwright/test';

test.describe('Audio Generation API', () => {
  test.skip('should generate a TTS audio file and validate the signed URL', async ({ request }) => {
    // Skipping this test because it requires a valid GEMINI_API_KEY with the correct permissions.
    // This test fails with a 403 Forbidden error in the current environment.
    const response = await request.post('/generate-tts-audio', {
      data: {
        text: 'Hello from the Playwright test suite!',
        style: 'a friendly and cheerful voice',
        voice_name: 'Zephyr',
      },
    });

    expect(response.status()).toBe(200);
    const body = await response.json();

    expect(body.audio_url).toContain('/audio/');
    expect(body.gcs_uri).toContain('gs://');
    expect(body.signed_url).toContain('storage.googleapis.com');

    // Verify the signed URL is valid by fetching the audio
    const audioResponse = await request.get(body.signed_url);
    expect(audioResponse.status()).toBe(200);
    expect(audioResponse.headers()['content-type']).toBe('audio/wav');
  });

  test('should return 422 for a missing text field', async ({ request }) => {
    const response = await request.post('/generate-tts-audio', {
      data: {
        style: 'a sad voice',
      },
    });
    expect(response.status()).toBe(422);
  });

  test.skip('should refresh a signed URL for an audio file successfully', async ({ request }) => {
    // Skipping this test because it depends on the successful generation of an audio file.
    // First, generate an audio file
    const generateResponse = await request.post('/generate-tts-audio', {
      data: {
        text: 'An audio file to be refreshed',
        style: 'a standard voice',
      },
    });
    expect(generateResponse.status()).toBe(200);
    const generateBody = await generateResponse.json();
    const audioUrl = generateBody.audio_url;

    // Then, retrieve a new signed URL from the /audio endpoint
    const refreshResponse = await request.get(audioUrl);
    expect(refreshResponse.status()).toBe(200);
    const refreshBody = await refreshResponse.json();
    expect(refreshBody.signed_url).toContain('storage.googleapis.com');
  });

  test('should return 404 for a non-existent audio refresh', async ({ request }) => {
    const response = await request.get('/api/v1/audio/this-file-does-not-exist.wav');
    expect(response.status()).toBe(404);
  });
});
