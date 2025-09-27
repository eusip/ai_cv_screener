#!/usr/bin/env python3
"""
Generate Markdown CVs from structured data.
"""

import argparse
import os
import logging
from pathlib import Path
from typing import List

from src.config import load_settings
from src.generation.profile_scaffolder import ProfileScaffolder
from src.generation.cv_generator import CVGenerator
from src.generation.validators import has_yaml_front_matter, parse_yaml_front_matter
from src.generation.postprocessor import clean_cv_content
from src.llm.lmstudio_client import LMStudioClient
from src.logging_utils import get_logger


def main():
    """Main function to generate Markdown CVs."""
    parser = argparse.ArgumentParser(description="Generate Markdown CVs")
    parser.add_argument("--n", type=int, default=30, help="Number of CVs to generate (default: 30)")
    parser.add_argument("--seed", type=int, default=42, help="Random seed (default: 42)")
    parser.add_argument("--out-dir", type=str, default="data/md", help="Output directory (default: data/md)")
    parser.add_argument("--roles", type=str, default="", help="Comma-separated list of roles")
    parser.add_argument("--languages", type=str, default="", help="Comma-separated list of programming languages")
    
    args = parser.parse_args()
    
    # Load settings
    settings = load_settings()
    
    # Set up logging
    logger = get_logger("cv_generator", settings.log_level)
    logger.info("Starting CV generation pipeline")
    
    # Parse roles and languages
    if args.roles:
        target_roles = [role.strip() for role in args.roles.split(",")]
    else:
        target_roles = settings.target_roles
    
    if args.languages:
        language_pool = [lang.strip() for lang in args.languages.split(",")]
    else:
        language_pool = settings.languages
    
    logger.info(f"Generating {args.n} CVs with seed {args.seed}")
    logger.info(f"Target roles: {target_roles}")
    logger.info(f"Language pool: {language_pool}")
    
    # Create output directory
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    logger.info(f"Output directory: {out_dir}")
    
    # Initialize components
    client = LMStudioClient(
        base_url=settings.lm_studio_base_url,
        api_key=settings.lm_studio_api_key,
        default_model=settings.llm_chat_model
    )
    
    generator = CVGenerator(client, logger)
    scaffolder = ProfileScaffolder(args.seed)
    
    # Generate CVs
    generated_count = 0
    for i in range(args.n):
        try:
            # Select a role for this CV
            role = target_roles[i % len(target_roles)]
            
            # Scaffold profile
            seed = args.seed + i
            profile = scaffolder.build(role, language_pool)
            logger.debug(f"Generated profile for {profile['name']} with role {role}")
            
            # Generate Markdown CV
            markdown_content = generator.generate_markdown(profile)
            
            # Clean up the generated content
            markdown_content = clean_cv_content(markdown_content)
            
            # Validate the generated content
            if not markdown_content.strip():
                logger.warning(f"Generated empty content for {profile['name']}, skipping")
                continue
            
            # Create YAML front matter
            yaml_front_matter = f"""---
id: {profile['id']}
name: {profile['name']}
email: {profile['email']}
phone: {profile['phone']}
location: {profile['location']}
links:
{chr(10).join(f'  {k}: {v}' for k, v in profile['links'].items())}
target_role: {profile['target_role']}
seniority: {profile['seniority']}
languages:
{chr(10).join(f'  - {lang}' for lang in profile['languages'])}
skills_core:
{chr(10).join(f'  - {skill}' for skill in profile['skills_core'])}
skills_secondary:
{chr(10).join(f'  - {skill}' for skill in profile['skills_secondary'])}
education_focus: {profile['education_focus']}
photo_filename: null
---"""

            # Combine YAML front matter with content
            full_content = f"{yaml_front_matter}\n\n{markdown_content}"
            
            # Validate the combined content
            if not has_yaml_front_matter(full_content):
                logger.warning(f"Generated CV for {profile['name']} missing YAML front matter, skipping")
                continue
            
            # Parse to ensure it's valid
            try:
                meta = parse_yaml_front_matter(full_content)
                logger.debug(f"Validated YAML for {meta.name}")
            except Exception as e:
                logger.warning(f"Failed to parse YAML for {profile['name']}: {e}, skipping")
                continue
            
            # Write to file
            filename = f"{profile['id']}.md"
            filepath = out_dir / filename
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(full_content)
            
            logger.info(f"Generated CV {i+1}/{args.n}: {filename}")
            generated_count += 1
            
        except Exception as e:
            logger.error(f"Failed to generate CV {i+1}: {e}")
            continue
    
    logger.info(f"CV generation complete! Generated {generated_count} CVs in {out_dir}")


if __name__ == "__main__":
    main()
