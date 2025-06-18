# Product Requirements Document: GenStudio

## 1. Introduction
*   **Product Name:** GenStudio
*   **Product Goal:** To empower enterprise marketing teams to conceptualize, create, adapt, and scale high-quality, on-brand media (images, video, audio) efficiently using Google Cloud's generative AI capabilities, all through an intuitive, collaborative, and workflow-centric platform.
*   **Problem Statement:** Enterprise marketers face immense pressure to deliver a high volume of diverse, localized, and brand-consistent media assets across numerous campaigns and channels. While Google Cloud offers powerful generative AI LLMs, leveraging them directly via APIs or the GCP console is technically prohibitive, lacks marketer-friendly workflows, doesn't support brand governance, and isn't designed for team collaboration. This creates bottlenecks, increases reliance on external agencies for even minor adaptations, and hinders the ability to rapidly test and iterate on creative concepts at scale.


## 2. Goals & Objectives

### 2.1. User Goals (Enterprise Marketers):
1.  Drastically reduce time and cost for media asset creation and adaptation.
2.  Easily generate a wide variety of on-brand creative options for A/B testing and personalization.
3.  Streamline the creation of localized campaign assets.
4.  Maintain strong brand consistency across all generated media.
5.  Foster better collaboration between creative, brand, and campaign teams.
6.  Enable faster response to market trends with relevant creative.

### 2.2. Business Goals (for Google Cloud):
1.  Drive significant adoption and consumption of Google Cloud's image, audio, voice, and video LLMs within enterprise accounts.
2.  Establish GenStudio as a leading enterprise-grade generative AI solution for marketing.
3.  Attract new enterprise customers to GCP seeking advanced AI creative tools.
4.  Create a strong moat by deeply integrating with the enterprise marketing workflow and GCP ecosystem.

### 2.3. Product Goals (for GenStudio MVP):
1.  Deliver robust functionality for generating and editing images, including text and logo overlays.
2.  Enable creation of simple videos by stitching scenes, adding text/logos, and syncing voiceovers.
3.  Provide a foundational "Brand Hub" for managing core brand assets (logos, colors, fonts).
4.  Support a manual storyboard creation process to plan video/campaign narratives.
5.  Ensure core enterprise CUJs (e.g., basic asset generation, simple adaptation) are significantly improved.

## 3. Target Audience (Enterprise Focus)

### 3.1. Persona 1: Maria, Global Campaign Manager
*   **Needs:** Orchestrates multi-channel campaigns across different regions. Needs assets localized (language, imagery, cultural nuances) quickly. Struggles with consistency and speed of adaptation from central creative.
*   **Wants:** A tool to empower regional teams to adapt centrally approved concepts/assets while maintaining brand control. Faster turnaround for localized creative.

### 3.2. Persona 2: Chloe, In-house Creative Lead/Designer
*   **Needs:** Produces a high volume of visual assets. Spends too much time on repetitive tasks (resizing, minor variations, simple video edits). Wants to focus on higher-value creative strategy.
*   **Wants:** An AI co-pilot to accelerate asset production, generate diverse options quickly, and handle mundane tasks. Easy way to apply brand elements.

### 3.3. Persona 3: David, Brand Guardian/Manager
*   **Needs:** Ensures all marketing communications adhere to brand guidelines. Worries about off-brand content proliferation with decentralized creation.
*   **Wants:** A system that embeds brand rules and assets directly into the creation process, providing guardrails and facilitating easier review/approval of AI-assisted content.

### 3.4. Persona 4: Ben, Product Marketing Manager
*   **Needs:** Rapidly generate assets for new product launches or feature updates (social media, website, short explainers). Needs to A/B test different messaging and visuals.
*   **Wants:** Ability to quickly visualize product concepts, create multiple ad variations, and get assets to market faster.

## 4. Critical User Journeys (CUJs)

### CUJ 1 Part 1: Rapid Core Asset Generation for a New Campaign Theme (Image & Storyboard)
*   **Actor:** Chloe (Creative Lead), supported by Ben (Product Marketing)
*   **Goal:** Quickly generate a diverse set of on-brand images and a short thematic video for a new campaign ("Sustainable Futures").
*   **Steps:**
    1.  **Project Setup:** Chloe creates a new project "Sustainable Futures Campaign" in GenStudio.
    2.  **Brand Alignment:** Chloe ensures the correct "Corporate Brand Kit" is associated with the project.
    3.  **Image Brainstorming & Generation (Image Studio):**
        *   Chloe inputs prompts like: "Lush green cityscape with futuristic solar panel architecture, optimistic mood, photorealistic, using [BrandColor_Primary] accents."
        *   She generates multiple image options, refines prompts (e.g., "add diverse group of people interacting with technology," "make it dawn lighting").
        *   She selects 5-7 strong hero images.
    4.  **Image Enhancement (Image Studio):**
        *   For selected images, Chloe uses the "Add Text" feature to overlay campaign taglines (e.g., "Building Tomorrow, Today") using approved brand fonts and colors.
        *   She uses the "Add Logo" feature to place the company logo subtly on each image, adhering to Brand Kit placement guidelines.
        *   She saves variations in different aspect ratios (16:9 for web, 1:1 for social).
    5.  **Video Concepting (Storyboard Creator):**
        *   Chloe outlines a 3-scene, 15-second video:
            *   Scene 1: Opening shot of the generated cityscape. Text: "Our Vision."
            *   Scene 2: Close-up of diverse people. Text: "Empowering Communities."
            *   Scene 3: Product shot (placeholder for now) with logo. Text: "Join the Movement."
        *   She adds the generated hero image to Scene 1 in the storyboard. For Scene 2, she might use another generated image or note a need for a specific new one.

### CUJ 1 Part 2: Rapid Core Asset Generation for a New Campaign Theme (Voiceover & Video)
*   **Actor:** Chloe (Creative Lead), supported by Ben (Product Marketing)
*   **Goal:** Quickly generate a diverse set of on-brand images and a short thematic video for a new campaign ("Sustainable Futures").
*   **Steps:**
*   To continue from CUJ 1 Part 1:
    6.  **Voiceover Generation (Audio Lab):**
        *   Chloe types/pastes a script for the 15-second video.
        *   She selects an approved brand voice (e.g., "Inspiring Female, English US").
        *   She generates and previews the voiceover, downloading the MP3/WAV.
    7.  **Video Assembly (Video Studio):**
        *   Chloe imports the selected generated images (and potentially a placeholder for the product shot) into the Video Studio timeline.
        *   She imports the generated voiceover.
        *   She uses the "Add Text" tool to add the on-screen text for each scene, ensuring brand font/color.
        *   She uses "Add Logo" for an end-card or watermark.
        *   She adjusts scene timings to sync with the voiceover.
        *   She uses simple "Crossfade" transitions between scenes.
    8.  **Review & Export:** Chloe previews the video, shares a link (future collaboration feature) with Ben for feedback. Once approved, she exports the images (JPG, PNG) and video (MP4).
*   **Key GenStudio Features Used:** Brand Hub (implicit), Image Studio (Text-to-Image, Image Editing, Add Text, Add Logo), Storyboard Creator, Audio Lab (Text-to-Speech), Video Studio (Scene Stitching, Add Text, Add Logo, Audio Sync, Basic Transitions).

### CUJ 2 Part 1: Localizing a Global Campaign Asset Set for a Specific Region (Image)
*   **Actor:** Maria (Global Campaign Manager) coordinating with a Regional Marketing Specialist.
*   **Goal:** Adapt a set of approved global campaign images and a short video for the Japan market.
*   **Steps:**
    1.  **Access Global Assets:** Maria navigates to the approved "Global Q3 Campaign" project in GenStudio, which contains master images and a master video.
    2.  **Regional Project Setup:** Maria creates a sub-project or linked project "Global Q3 Campaign - Japan."
    3.  **Image Adaptation (Image Studio):**
        *   The Regional Specialist selects a master image (e.g., diverse group in a generic city).
        *   Using Image-to-Image (inpainting/outpainting or prompt modification):
            *   Prompt: "Modify this image to show a recognizable Berlin landmark (e.g., Brandenburg Gate) in the background, maintain similar model diversity but ensure clothing styles are appropriate for a Japan summer." (Note: The prompt example uses Berlin, but the goal is Japan. Assuming this is a placeholder/example of capability rather than a strict requirement mismatch.)
        *   The specialist generates variations and selects the best fit.
        *   The specialist uses "Add Text" to replace English taglines with approved Japan translations, using the Brand Kit fonts. The logo remains.

### CUJ 2 Part 2: Localizing a Global Campaign Asset Set for a Specific Region (Video & Text)
*   **Actor:** Maria (Global Campaign Manager) coordinating with a Regional Marketing Specialist.
*   **Goal:** Adapt a set of approved global campaign images and a short video for the Japan market.
*   **Steps:**
    4.  **Video Adaptation - Visuals (Video Studio):**
        *   The Regional Specialist opens the master video in the Video Studio.
        *   They replace specific scenes with the newly generated/adapted Japan-specific images.
        *   They ensure scene timing and transitions still work.
    5.  **Video Adaptation - Text & Audio (Audio Lab & Video Studio):**
        *   **Text:** All on-screen text overlays are updated with Japan translations in the Video Studio.
        *   **Voiceover:** The English script is translated to Japan (assume this happens outside GenStudio for MVP, or with a future integrated translation feature). The Regional Specialist uses Audio Lab to generate a Japan voiceover with an appropriate voice.
        *   The new Japan voiceover is imported into the Video Studio project and synced with the visuals.
    6.  **Export:** The localized Japanese images and video are exported.
*   **Key GenStudio Features Used:** Brand Hub (implicit), Image Studio (Image-to-Image, Add Text, Add Logo), Video Studio (Scene Replacement, Add Text, Audio Sync), Audio Lab (Text-to-Speech).

### CUJ 3 Part 1: Generating Multiple Ad Variations for A/B Testing (Image only)
*   **Actor:** Ben (Product Marketing Manager)
*   **Goal:** Create 3 image ad variations and 2 short video ad variations for a new feature launch to test different messaging and visuals.
*   **Steps:**
    1.  **Core Asset Creation:** Ben (or Chloe) generates a primary image and a short base video snippet (5-7 seconds) highlighting the new feature using Image Studio and Video Studio.
    2.  **Image Ad Variations (Image Studio):**
        *   **Variation A (Benefit-focused):** Ben duplicates the primary image. Uses "Add Text" to overlay "Unlock 50% More Efficiency!" and a specific CTA. Adds the company logo.
        *   **Variation B (Intrigue-focused):** Duplicates primary image. Uses "Add Text" for "The Future of [Product Category] is Here." and a different CTA. Adds logo.
        *   **Variation C (Visual Alt):** Ben uses the primary image as a base for image-to-image, prompting "Same scene, but with a bolder color palette and more dynamic lighting." Adds the same text as Variation A but with a slightly different layout. Adds logo.

### CUJ 3 Part 2: Generating Multiple Ad Variations for A/B Testing (Image & Video)
*   **Actor:** Ben (Product Marketing Manager)
*   **Goal:** Create 3 image ad variations and 2 short video ad variations for a new feature launch to test different messaging and visuals.
*   **Steps:**
    3.  **Video Ad Variations (Video Studio):**
        *   **Base Video:** A 5-second video showing the feature in action.
        *   **Variation 1 (Fast & Punchy):** Ben uses the base video. Adds dynamic text overlays appearing quickly. Uses an upbeat, short voiceover generated in Audio Lab: "New Feature! Supercharge your workflow. Try it now!" Adds logo.
        *   **Variation 2 (Problem/Solution):** Ben creates a new 2-scene sequence in Storyboard Creator:
            *   Scene 1 (Problem): Stock image/simple generated graphic depicting a common pain point. Text: "Tired of [Problem]?"
            *   Scene 2 (Solution): The base video snippet showing the new feature. Text: "[Feature Name] Solves It!"
            *   He generates a slightly different voiceover in Audio Lab.
            *   He assembles these in Video Studio, adding text, logo, and syncing the new voiceover.
    4.  **Export & Naming:** Ben exports all variations, ensuring clear naming conventions for A/B testing tracking (e.g., "FeatureX_ImgAd_Benefit_V1", "FeatureX_VidAd_Fast_V1").
*   **Key GenStudio Features Used:** Image Studio (Text-to-Image, Image Editing, Add Text, Add Logo, Image-to-Image), Video Studio (Scene Stitching, Add Text, Add Logo, Audio Sync), Audio Lab (Text-to-Speech), Storyboard Creator.

## 5. Features (Organized by Module)

### 5.1. GenStudio Core & Workspace:
1.  User Authentication & Authorization (Google Identity, role-based access - future).
2.  Project-based workspace: Create, organize, and manage creative projects.
3.  Dashboard: Overview of recent projects, pending tasks (future), notifications (future).
4.  Asset Library (within each project): Store and manage generated images, videos, audio. Supports manual keyword tagging and search by tags/filenames.

### 5.2. Brand Hub (MVP):
1.  Logo Management: Upload multiple logo versions (color, mono, reversed).
2.  Color Palette: Define primary, secondary, accent brand colors (hex codes).
3.  Font Management: Upload approved brand fonts (TTF, OTF, WOFF). Define usage (headline, body).
4.  (Future: Tone of voice guidelines, imagery style guides, approved taglines, legal disclaimers).

### 5.3. Image Studio (Powered by Imagen 3):
1.  **Text-to-Image Generation:**
    *   Prompt input, negative prompt.
    *   Style selection (photorealistic, illustration, etc.).
    *   Aspect ratio controls (e.g., 1:1, 16:9, 4:3, 3:2, custom).
    *   Number of variations.
    *   Integration with Brand Hub for color palette suggestions/influence (future).
2.  **Image Editing & Enhancement:**
    *   Upload existing images for modification.
    *   Basic Edits: Crop, resize.
    *   Generative Edits: Inpainting (object removal/addition), outpainting (expand canvas), reference image support, ControlNet (potential future enhancement).
    *   Add Text Overlays: Select brand fonts, colors, size, basic alignment.
    *   Add Logos: Select from Brand Hub, resize, position (with snapping/guidelines). Opacity control.
3.  **Output:** Download (JPG, PNG), save to project asset library.

### 5.4. Audio Lab (Powered by Chirp):
1.  **Text-to-Speech (TTS):**
    *   Paste/type script.
    *   Select language, voice, style (e.g., professional, conversational, energetic from available GCP voices).
    *   Preview audio.
    *   Control speed, pitch (if API allows).
2.  (Future: Simple audio editing - trim, fade. Background music library. Speech-to-Text for captioning. AI voice cloning - with ethical safeguards).
3.  **Output:** Download (MP3, WAV), save to project asset library.

### 5.5. Video Studio (Veo 2):
1.  Storyboard Importer (from Storyboard Creator): Pre-populate timeline based on storyboard.
2.  **Scene-Based Assembly:**
    *   Import images (from GenStudio library) or short video clips (upload, future GenAI video).
    *   Arrange scenes on a timeline.
    *   Stitch multiple scenes together.
3.  **Editing per Scene:**
    *   Add Text Overlays: Select brand fonts, colors, size, basic animation (fade in/out - future).
    *   Add Logos/Watermarks: Select from Brand Hub, position, opacity, duration.
4.  **Audio Track:**
    *   Add voiceover (from Audio Lab or upload).
    *   Add background music (upload or future library).
    *   Basic volume controls per track.
5.  **Transitions:** Simple transitions between scenes (e.g., crossfade, wipe - MVP).
6.  **Output:** Preview video, download (MP4), save to project asset library.

### 5.6. Storyboard Creator (MVP - Manual):
1.  Create scenes: Add title, description/script snippet for each scene.
2.  Visual placeholder: Upload reference image or link to an existing asset in the library.
3.  Add notes for on-screen text, VO, SFX.
4.  Reorder scenes.
5.  (Future - AI-Assisted Storyboarding: Input script/concept -> AI suggests scenes, image prompts, text snippets).
6.  Output: Viewable storyboard within GenStudio, export to PDF (future), send to Video Studio.

## 6. Design & UX Principles
*   **Intuitive & Effortless:** Marketer-friendly, not developer-focused. Minimal learning curve.
*   **Workflow-Centric:** Design around common marketing tasks and journeys.
*   **Brand Empowering:** Make it easy to stay on-brand, with built-in guardrails.
*   **AI as a Co-Pilot:** Augment human creativity, don't replace it. Provide control and refinement options.
*   **Efficiency & Speed:** Streamline repetitive tasks, enable rapid iteration.
*   **Collaborative (Future Vision):** Design for team-based workflows, reviews, and approvals.
*   **Visually Appealing & Modern:** A professional tool that inspires creativity.
