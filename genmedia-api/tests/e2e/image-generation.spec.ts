import { test, expect } from '@playwright/test';

test.describe('Image Generation API - Success Scenarios', () => {
  test('should generate a single image with imagen4', async ({ request }) => {
    const response = await request.post('/generate-image', {
      data: {
        prompt: 'A beautiful landscape',
        model: 'imagen4',
      },
    });
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.generated_images).toHaveLength(1);
    expect(body.generated_images[0].image_url).toContain('/images/');
    expect(body.generated_images[0].gcs_uri).toContain('gs://');
  });

  test('should generate a JPEG image with imagen4-ultra and a negative prompt', async ({ request }) => {
    const response = await request.post('/generate-image', {
      data: {
        prompt: 'A photorealistic image of a delicious pizza',
        model: 'imagen4-ultra',
        negative_prompt: 'anchovies',
        output_mime_type: 'image/jpeg',
      },
    });
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.generated_images).toHaveLength(1);
    expect(body.generated_images[0].image_url).toContain('.jpg');
    expect(body.generated_images[0].gcs_uri).toContain('.jpg');
  });

  const aspectRatios = ['1:1', '3:4', '4:3', '9:16', '16:9'];
  for (const aspectRatio of aspectRatios) {
    test(`should generate 2 images with aspect ratio ${aspectRatio} using imagen-fast`, async ({ request }) => {
      const response = await request.post('/generate-image', {
        data: {
          prompt: `A test image with aspect ratio ${aspectRatio}`,
          model: 'imagen-fast',
          number_of_images: 2,
          aspect_ratio: aspectRatio,
        },
      });
      expect(response.status()).toBe(200);
      const body = await response.json();
      expect(body.generated_images).toHaveLength(2);
      for (const image of body.generated_images) {
        expect(image.image_url).toContain('/images/');
        expect(image.gcs_uri).toContain('gs://');
      }
    });
  }

  test('should retrieve a generated image successfully', async ({ request }) => {
    // First, generate an image
    const generateResponse = await request.post('/generate-image', {
      data: {
        prompt: 'An image to be retrieved',
        model: 'imagen4',
      },
    });
    expect(generateResponse.status()).toBe(200);
    const generateBody = await generateResponse.json();
    const imageUrl = generateBody.generated_images[0].image_url;

    // Then, retrieve the image using the URL
    const retrieveResponse = await request.get(imageUrl);
    expect(retrieveResponse.status()).toBe(200);
    expect(retrieveResponse.headers()['content-type']).toContain('image/'); // Check for image content type
  });
});

test.describe('Image Generation API - Error Handling', () => {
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
      expectedError: /Input should be 'block_low_and_above', 'block_medium_and_above', 'block_only_high' or 'block_none'/,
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
