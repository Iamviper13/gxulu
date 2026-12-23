import { defineCollection, z } from "astro:content";
import { glob } from "astro/loaders";

// Content editors write YAML by hand. YAML turns unquoted dates into
// Date objects and unquoted years into numbers. The schema accepts
// both forms and normalises them, so writing an honest entry never
// requires knowing YAML's rules.
const dateish = z.union([
  z.string(),
  z.date().transform((d) => d.toISOString().slice(0, 10)),
]);

const stringish = z.union([
  z.string(),
  z.number().transform((n) => String(n)),
]);

const baseSchema = z.object({
  title: z.string(),
  status: z.enum(["confirmed", "awaiting", "record"]).default("awaiting"),
  last_reviewed: dateish,
  confirmed_by: z.string().optional(),
  confirmed_date: dateish.optional(),
  summary: z.string().optional(),
});

export const collections = {
  story: defineCollection({
    loader: glob({ pattern: "**/*.md", base: "./src/content/story" }),
    schema: baseSchema,
  }),
  places: defineCollection({
    loader: glob({ pattern: "**/*.md", base: "./src/content/places" }),
    schema: baseSchema.extend({
      location: z.string().optional(),
      why_it_matters: z.string().optional(),
      elder_note: z.string().optional(),
    }),
  }),
  churches: defineCollection({
    loader: glob({ pattern: "**/*.md", base: "./src/content/churches" }),
    schema: baseSchema.extend({
      founding: stringish.optional(),
      early_leaders: z.string().optional(),
    }),
  }),
  people: defineCollection({
    loader: glob({ pattern: "**/*.md", base: "./src/content/people" }),
    schema: baseSchema.extend({
      role: z.string().optional(),
    }),
  }),
};
