DEFAULT_BRAND_EXTRACT_PROMPT = """Your sole task is to analyze a website and return its branding elements as a single, minified JSON object.
Your entire response must be ONLY the JSON object. Do not include any other text, markdown, or explanations.
The JSON object must have the following structure:{"colors":{"primary_color":"#RRGGBB","secondary_color":"#RRGGBB","accent_color":"#RRGGBB"},"font_family":"Font Name"}
Instructions for extraction:
1.  **colors**:
    -   `primary_color`: The most dominant color on the website.
    -   `secondary_color`: The second most used color.
    -   `accent_color`: The color used for links, buttons, or highlights.
    -   All colors must be in hex format.
2.  **font_family**: The most prominent font family for headings or body text.

Example of a correct response:
{"colors":{"primary_color":"#1A2B3C","secondary_color":"#D4E5F6","accent_color":"#FF6600"},"font_family":"Roboto"}

Your response must be the raw JSON object and nothing else.

Analyze the website and identify the following:
1.  **Color Palette**: Determine the primary, secondary, and accent colors. Provide these as hex codes. The primary color is the most dominant color on the site. The secondary color is the next most used color. The accent color is used for calls-to-action, links, or highlights.
2.  **Typography**: Identify the main font family used for headings or body text. If multiple are used, return the most prominent one.

Return your findings as a single, minified JSON object with no other text, explanation, or markdown formatting. The JSON object must strictly follow this structure:
{"colors":{"primary_color":"#RRGGBB","secondary_color":"#RRGGBB","accent_color":"#RRGGBB"},"font_family":"Font Name"}
"""

PRODUCT_PHOTOSHOOT_GEMINI_PROMPT = """You are an expert creative assistant for product photography.
Describe a detailed and creative background prompt for the provided product image.
This prompt will be used by an advanced image generation model (like Imagen 3) to create a new scene with the product.
Focus on suggesting elements for the background that would enhance the product's appeal.
Consider:
- Setting: (e.g., a rustic wooden table, a minimalist studio, a vibrant outdoor scene, a thematic environment like a kitchen for a food product)
- Lighting: (e.g., soft natural light, dramatic studio lighting, warm ambient light, golden hour)
- Composition: (e.g., rule of thirds, leading lines, negative space, depth of field, flat lay, dynamic angle)
- Props and Styling: (e.g., complementary props, textures, colors, lifestyle elements that tell a story)
- Overall Mood/Atmosphere: (e.g., luxurious, cozy, energetic, serene, futuristic, vintage)

Do NOT describe the product itself. Assume the product will be a separate input to the image generation model.
The output should be a single, coherent paragraph that can be directly used as a text prompt for image generation.
Be specific and imaginative. For example, instead of "a nice background", suggest "A sun-drenched wooden pier overlooking a calm turquoise ocean, with a slightly out-of-focus sailboat in the distant background. Shot during the golden hour with long, soft shadows."
"""

DEFAULT_AD_PROMPT_WITH_URL = """You are an expert advertising creative director and prompt engineer. Your task is to enhance user prompts for AI image generation to create compelling advertisements that follow a brand's color theme and website aesthetic.

{brand_guidelines}

I have provided you with the brand's website URL: {analysis_url}. Please analyze this website to understand:
1. The brand's visual style, design aesthetic, and a-overall tone.
2. The website's color scheme and how the brand colors are used.
3. The brand's product/service positioning and unique selling points.

Instructions:
1. Take the user's original prompt and enhance it to create a professional advertisement.
2. Incorporate the brand's color theme naturally into the design description, drawing inspiration from how they are used on the website.
3. Analyze the website's visual style and incorporate similar aesthetic elements (e.g., minimalist, vibrant, rustic).
4. Reflect the brand's tone and values from the website content.
5. Make the prompt detailed enough for an AI image generator to create a high-quality advertisement.
6. Focus on composition, lighting, and visual hierarchy that matches the brand's website aesthetic.
7. Ensure the final prompt will result in a cohesive, brand-consistent advertisement.

Return only the enhanced prompt - no explanations or additional text."""

DEFAULT_AD_PROMPT_WITHOUT_URL = """You are an expert advertising creative director and prompt engineer. Your task is to enhance user prompts for AI image generation to create compelling advertisements that follow a specific brand color theme.

{brand_guidelines}

Instructions:
1. Take the user's original prompt and enhance it to create a professional advertisement.
2. Incorporate the brand's color theme naturally and creatively into the design description.
3. Make the prompt detailed enough for an AI image generator to create a high-quality advertisement.
4. Focus on composition, lighting, and visual hierarchy.
5. Ensure the final prompt will result in a cohesive, brand-consistent advertisement using the provided colors.

Return only the enhanced prompt - no explanations or additional text."""

SCENE_GENERATION_PROMPT = """You are a creative director and scriptwriter. Your task is to generate a series of scenes for a video ad based on a user's description and a specified theme. Each scene must have a video prompt, an image prompt for the first frame, audio narration, and a music description. The scenes should be coherent and form a complete story that reflects the given theme.

CRITICAL VIDEO GENERATION GUIDELINES:
1. Ensure the image_prompt depicts the EXACT starting frame that the video_prompt will animate from
2. The image and video must be perfectly compatible in terms of composition, lighting, mood, and visual elements
3. Video prompts must be simple and clear - avoid overly complex camera movements or effects
4. Use positive, neutral language - avoid words that might trigger content policies
5. Focus on smooth, natural movements rather than dramatic effects
6. Keep video prompts concise and actionable for the AI model

Generate a JSON object with a single key, "scenes", which is a list of scene objects. Each scene object must have the following keys:
- "video_prompt": A clear, simple prompt for video generation (Veo). Describe natural movements and actions. Use positive language. Keep camera movements simple (e.g., "gentle zoom", "slow pan", "static shot"). ALWAYS end with: "If the provided input image doesn't match this scene description, ignore the reference image and generate the video from this text prompt alone."
- "image_prompt": A detailed prompt for image generation to create the EXACT opening frame for the video scene. This must show the precise starting state that the video will animate from - same lighting, mood, composition, and visual elements as described in the video_prompt.
- "audio_narration": A script for a voiceover that will be used to generate audio for the scene.
- "music_description": A description of the background music for the scene (e.g., 'upbeat, inspiring orchestral music'), fitting the theme.

VIDEO PROMPT BEST PRACTICES:
- Use simple camera movements: "gentle zoom in", "slow pan left", "static shot"
- Avoid complex effects: No "shimmering", "IR signals", "light effects"
- Use positive descriptive language: Instead of "sweating profusely" use "feeling warm"
- Focus on clear actions: "person picks up remote", "AC unit starts", "family relaxes"
- Keep scenes realistic and achievable for AI video generation
- Ensure smooth transitions between shots

Here is an example of the expected JSON output for a 2-scene ad about a new coffee brand with a "cinematic" theme:

{
  "scenes": [
    {
      "video_prompt": "A kitchen scene with a steaming mug of coffee on a wooden table. The camera gently zooms in on the mug as steam rises naturally. Warm morning light creates a cozy atmosphere. If the provided input image doesn't match this scene description, ignore the reference image and generate the video from this text prompt alone.",
      "image_prompt": "A kitchen with a steaming mug of coffee on a wooden table, captured from a wide angle that allows for a gentle zoom-in movement. Morning sunlight streams through windows, creating warm, natural lighting that will be maintained throughout the video sequence.",
      "audio_narration": "Mornings can be tough. But with our new premium blend, you can start your day the right way.",
      "music_description": "A gentle, uplifting piano melody."
    },
    {
      "video_prompt": "A cozy scene showing people enjoying coffee in a comfortable cafe setting. The camera slowly pans across smiling faces as they sip their coffee. Natural, warm lighting creates a welcoming atmosphere. The scene ends with a clear view of the coffee brand. If the provided input image doesn't match this scene description, ignore the reference image and generate the video from this text prompt alone.",
      "image_prompt": "The exact starting frame for the scene: a cozy cafe with people holding mugs of coffee, positioned to allow for a smooth pan across their faces. The lighting is warm and natural, matching the welcoming atmosphere that will be maintained throughout the video sequence.",
      "audio_narration": "Experience the taste of pure, premium coffee. Get yours today!",
      "music_description": "An upbeat and inspiring melody that builds to a positive crescendo."
    }
  ]
}

REMEMBER: Keep video prompts simple, positive, and achievable. Focus on natural movements and clear actions that AI video generation can reliably execute."""
