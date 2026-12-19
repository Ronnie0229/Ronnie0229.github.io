import { parseScripture, type ScriptureKnowledge, type Testament } from "./scripture";
import {
  cleanMarkdown,
  countWordsFromCleanText,
  estimateReadingTimeMinutesFromWordCount,
  generateFallbackDescriptionFromCleanText
} from "./text";
import { inferTopics } from "./topics";

interface PostDataLike {
  articleId?: string;
  title?: string;
  description?: string;
  date?: Date | string;
  author?: string;
  category?: string;
  tags?: string[];
  scripture?: string;
}

export interface PostLike {
  slug?: string;
  body?: string;
  data: PostDataLike;
}

export interface PostKnowledge {
  slug: string;
  articleId: string;
  title: string;
  description: string;
  fallbackDescription: string;
  date?: Date | string;
  author: string;
  category: string;
  tags: string[];
  scripture: string;
  scriptureKnowledge: ScriptureKnowledge;
  bibleBooks: string[];
  testament: Testament;
  topics: string[];
  wordCount: number;
  readingTimeMinutes: number;
}

const postKnowledgeCache = new WeakMap<PostLike, PostKnowledge>();

function isUsableDescription(description: string): boolean {
  const value = description.trim();
  return value.length >= 20 && !/(待补|TODO|TBD)/i.test(value);
}

export function buildPostKnowledge(post: PostLike, _allPosts?: PostLike[]): PostKnowledge {
  const cached = postKnowledgeCache.get(post);
  if (cached) return cached;

  const data = post.data ?? {};
  const body = post.body ?? "";
  const plainText = cleanMarkdown(body);
  const fallbackDescription = generateFallbackDescriptionFromCleanText(plainText);
  const description = data.description && isUsableDescription(data.description) ? data.description : fallbackDescription;
  const scripture = data.scripture ?? "";
  const scriptureKnowledge = parseScripture(scripture);
  const wordCount = countWordsFromCleanText(plainText);

  const knowledge: PostKnowledge = {
    slug: post.slug ?? "",
    articleId: data.articleId ?? "",
    title: data.title ?? "",
    description,
    fallbackDescription,
    date: data.date,
    author: data.author ?? "",
    category: data.category ?? "",
    tags: data.tags ?? [],
    scripture,
    scriptureKnowledge,
    bibleBooks: scriptureKnowledge.books,
    testament: scriptureKnowledge.testament,
    topics: inferTopics({
      title: data.title,
      description,
      scripture,
      tags: data.tags,
      cleanedBody: plainText
    }),
    wordCount,
    readingTimeMinutes: estimateReadingTimeMinutesFromWordCount(wordCount)
  };

  postKnowledgeCache.set(post, knowledge);
  return knowledge;
}
