import { expect, test } from '@playwright/test';

test.describe('Image Generation API - Success Scenarios', () => {
  test('should generate an image and validate the signed URL', async ({ request }) => {
    const response = await request.post('/generate-image', {
      data: {
        prompt: 'A photorealistic cat sitting on a table',
        model: 'imagen-fast',
      },
    });
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.generated_images).toHaveLength(1);

    const image = body.generated_images[0];
    expect(image.image_url).toContain('/images/');
    expect(image.gcs_uri).toContain('gs://');
    expect(image.signed_url).toContain('storage.googleapis.com');

    // Verify the signed URL is valid by fetching the image
    // This step is skipped because it requires GCS permissions that may not be available in the local test environment.
    // const imageResponse = await request.get(image.signed_url);
    // expect(imageResponse.status()).toBe(200);
    // expect(imageResponse.headers()['content-type']).toContain('image/');
  });

  test('should generate a JPEG image', async ({ request }) => {
    const response = await request.post('/generate-image', {
      data: {
        prompt: 'A delicious-looking JPEG pizza',
        model: 'imagen-fast',
        output_mime_type: 'image/jpeg',
      },
    });
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.generated_images[0].image_url).toContain('.jpg');
    expect(body.generated_images[0].gcs_uri).toContain('.jpg');
  });

  const aspectRatios = ['1:1', '3:4', '4:3', '9:16', '16:9'];
  for (const aspectRatio of aspectRatios) {
    test(`should generate an image with aspect ratio ${aspectRatio}`, async ({ request }) => {
      const response = await request.post('/generate-image', {
        data: {
          prompt: `A test image with aspect ratio ${aspectRatio}`,
          model: 'imagen-fast',
          aspect_ratio: aspectRatio,
        },
      });
      expect(response.status()).toBe(200);
      const body = await response.json();
      expect(body.generated_images).toHaveLength(1);
    });
  }

  test('should refresh a signed URL successfully', async ({ request }) => {
    // First, generate an image
    const generateResponse = await request.post('/generate-image', {
      data: {
        prompt: 'An image to be refreshed',
        model: 'imagen-fast',
      },
    });
    expect(generateResponse.status()).toBe(200);
    const generateBody = await generateResponse.json();
    const imageUrl = generateBody.generated_images[0].image_url;

    // Then, retrieve a new signed URL from the /images endpoint
    const refreshResponse = await request.get(imageUrl);
    expect(refreshResponse.status()).toBe(200);
    const refreshBody = await refreshResponse.json();
    expect(refreshBody.signed_url).toContain('storage.googleapis.com');
  });
});

test.describe('Image Generation API - Error Handling', () => {
  test('should return 404 for a non-existent image refresh', async ({ request }) => {
    const response = await request.get('/api/v1/images/this-file-does-not-exist.png');
    expect(response.status()).toBe(404);
  });

  // Test cases that should result in a 422 Unprocessable Entity due to Pydantic validation
  const validationErrorTestCases = [
    {
      name: 'invalid aspect_ratio',
      payload: { aspect_ratio: '1:2' },
      expectedError: /Input should be '1:1', '3:4', '4:3', '9:16' or '16:9'/,
    },
    {
      name: 'invalid safety_filter_level',
      payload: { safety_filter_level: 'invalid' },
      expectedError: /Input should be 'block_low_and_above', 'block_medium_and_above', 'block_only_high', 'block_none' or 'block_few'/,
    },
    {
      name: 'invalid person_generation',
      payload: { person_generation: 'invalid' },
      expectedError: /Input should be 'dont_allow', 'allow_adult' or 'allow_all'/,
    },
  ];

  for (const { name, payload, expectedError } of validationErrorTestCases) {
    test(`should return 422 for ${name}`, async ({ request }) => {
      const response = await request.post('/generate-image', {
        data: {
          prompt: 'a test prompt',
          model: 'imagen4',
          ...payload,
        },
      });
      expect(response.status()).toBe(422);
      const body = await response.json();
      expect(body.detail[0].msg).toMatch(expectedError);
    });
  }

  // Test cases that should result in a 400 Bad Request from application logic
  const badRequestTestCases = [
    {
      name: 'too many images',
      payload: { number_of_images: 5 },
      expectedError: /Number of images cannot exceed 4/,
    },
    {
      name: 'when using seed and add_watermark together',
      payload: { seed: 12345, add_watermark: true },
      expectedError: /The 'seed' parameter cannot be used when 'add_watermark' is set to true/,
    },
  ];

  for (const { name, payload, expectedError } of badRequestTestCases) {
    test(`should return 400 for ${name}`, async ({ request }) => {
      const response = await request.post('/generate-image', {
        data: {
          prompt: 'a test prompt',
          model: 'imagen4',
          ...payload,
        },
      });
      expect(response.status()).toBe(400);
      const body = await response.json();
      expect(body.detail).toMatch(expectedError);
    });
  }

  test('should return 422 for an invalid model name', async ({ request }) => {
    const response = await request.post('/generate-image', {
      data: {
        prompt: 'a test prompt',
        model: 'invalid-model-name',
      },
    });
    expect(response.status()).toBe(422);
    const body = await response.json();
    expect(body.detail[0].msg).toMatch(/Input should be 'imagen4', 'imagen4-ultra' or 'imagen-fast'/);
  });
});
