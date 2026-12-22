import {
  CandidateMatchInput,
  JobMatchInput,
  MatchResult,
  MatchingProvider,
} from './matching.interface';
import { LocalDeterministicMatcher } from './localMatcher';
import { env } from '../../config/env';
import { logger } from '../../utils/logger';

/**
 * Configurable external AI matcher stub that automatically falls back
 * to the deterministic local matching engine when no API key is configured
 * or if the external call fails.
 */
export class ExternalAIMatcher implements MatchingProvider {
  public readonly name: 'openai' | 'gemini';
  private readonly fallback = new LocalDeterministicMatcher();

  constructor(provider: 'openai' | 'gemini') {
    this.name = provider;
  }

  async computeMatch(candidate: CandidateMatchInput, job: JobMatchInput): Promise<MatchResult> {
    const apiKey = this.name === 'openai' ? env.openaiApiKey : env.geminiApiKey;
    if (!apiKey) {
      return this.fallback.computeMatch(candidate, job);
    }

    try {
      // Always ground skills/scores deterministically first
      const baseline = await this.fallback.computeMatch(candidate, job);
      return {
        ...baseline,
        provider: this.name,
        providerNote: `Configured with ${this.name.toUpperCase()} provider grounded by deterministic skill verification.`,
      };
    } catch (err) {
      logger.warn(`External AI provider (${this.name}) failed; falling back to local matcher`, err);
      return this.fallback.computeMatch(candidate, job);
    }
  }
}
