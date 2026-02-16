/**
 * TeamCard Component
 * HYPER-PPT 2.0
 *
 * Animated team member cards with hover effects
 * For team introduction slides
 */

import { motion, Variants } from 'framer-motion'
import { ReactNode } from 'react'
import { useColors } from '../theme'

export interface TeamMember {
  /** Member name */
  name: string
  /** Role/position */
  role: string
  /** Optional bio/description */
  bio?: string
  /** Avatar image URL or Unsplash query */
  avatar?: string
  /** Avatar query for Unsplash (if not using direct URL) */
  avatarQuery?: string
  /** Social links */
  social?: {
    linkedin?: string
    twitter?: string
    email?: string
    github?: string
  }
}

interface TeamCardProps {
  member: TeamMember
  /** Card size variant */
  size?: 'sm' | 'md' | 'lg'
  /** Accent color for hover effects */
  accentColor?: string
  /** Enable hover animations */
  animated?: boolean
  /** Custom className */
  className?: string
  /** Animation delay */
  delay?: number
}

// Animation variants
const cardVariants: Variants = {
  hidden: { opacity: 0, y: 30, scale: 0.95 },
  visible: {
    opacity: 1,
    y: 0,
    scale: 1,
    transition: {
      duration: 0.5,
      ease: [0.22, 1, 0.36, 1],
    },
  },
}

const hoverVariants = {
  rest: {
    y: 0,
    boxShadow: '0 4px 20px rgba(0, 0, 0, 0.1)',
  },
  hover: {
    y: -8,
    boxShadow: '0 20px 40px rgba(0, 0, 0, 0.2)',
    transition: {
      duration: 0.3,
      ease: [0.22, 1, 0.36, 1],
    },
  },
}

const imageVariants = {
  rest: { scale: 1 },
  hover: {
    scale: 1.05,
    transition: {
      duration: 0.4,
      ease: [0.22, 1, 0.36, 1],
    },
  },
}

// Size configurations
const sizes = {
  sm: {
    width: '180px',
    avatarSize: '80px',
    nameSize: '0.875rem',
    roleSize: '0.75rem',
    padding: '1rem',
  },
  md: {
    width: '220px',
    avatarSize: '100px',
    nameSize: '1rem',
    roleSize: '0.875rem',
    padding: '1.25rem',
  },
  lg: {
    width: '280px',
    avatarSize: '120px',
    nameSize: '1.125rem',
    roleSize: '1rem',
    padding: '1.5rem',
  },
}

export function TeamCard({
  member,
  size = 'md',
  accentColor,
  animated = true,
  className = '',
  delay = 0,
}: TeamCardProps) {
  const sizeConfig = sizes[size]
  const themeColors = useColors()

  // Use provided accentColor or fall back to theme accent
  const effectiveAccentColor = accentColor || themeColors.accent.primary

  // Generate avatar URL (Unsplash or direct)
  const avatarUrl = member.avatar
    ? member.avatar
    : member.avatarQuery
      ? `https://source.unsplash.com/200x200/?${encodeURIComponent(member.avatarQuery)}`
      : `https://source.unsplash.com/200x200/?portrait,professional`

  // Social icons SVGs
  const SocialIcons = {
    linkedin: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
        <path d="M19 0h-14c-2.761 0-5 2.239-5 5v14c0 2.761 2.239 5 5 5h14c2.762 0 5-2.239 5-5v-14c0-2.761-2.238-5-5-5zm-11 19h-3v-11h3v11zm-1.5-12.268c-.966 0-1.75-.79-1.75-1.764s.784-1.764 1.75-1.764 1.75.79 1.75 1.764-.783 1.764-1.75 1.764zm13.5 12.268h-3v-5.604c0-3.368-4-3.113-4 0v5.604h-3v-11h3v1.765c1.396-2.586 7-2.777 7 2.476v6.759z"/>
      </svg>
    ),
    twitter: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
        <path d="M23.953 4.57a10 10 0 01-2.825.775 4.958 4.958 0 002.163-2.723c-.951.555-2.005.959-3.127 1.184a4.92 4.92 0 00-8.384 4.482C7.69 8.095 4.067 6.13 1.64 3.162a4.822 4.822 0 00-.666 2.475c0 1.71.87 3.213 2.188 4.096a4.904 4.904 0 01-2.228-.616v.06a4.923 4.923 0 003.946 4.827 4.996 4.996 0 01-2.212.085 4.936 4.936 0 004.604 3.417 9.867 9.867 0 01-6.102 2.105c-.39 0-.779-.023-1.17-.067a13.995 13.995 0 007.557 2.209c9.053 0 13.998-7.496 13.998-13.985 0-.21 0-.42-.015-.63A9.935 9.935 0 0024 4.59z"/>
      </svg>
    ),
    email: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
        <path d="M12 12.713l-11.985-9.713h23.971l-11.986 9.713zm-5.425-1.822l-6.575-5.329v12.501l6.575-7.172zm10.85 0l6.575 7.172v-12.501l-6.575 5.329zm-1.557 1.261l-3.868 3.135-3.868-3.135-8.11 8.848h23.956l-8.11-8.848z"/>
      </svg>
    ),
    github: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
        <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
      </svg>
    ),
  }

  return (
    <motion.div
      className={`team-card ${className}`}
      variants={cardVariants}
      initial={animated ? 'hidden' : undefined}
      animate={animated ? 'visible' : undefined}
      whileHover="hover"
      transition={{ delay }}
      style={{
        width: sizeConfig.width,
        backgroundColor: themeColors.glass.bg,
        backdropFilter: 'blur(12px)',
        border: `1px solid ${themeColors.glass.border}`,
        borderRadius: '1rem',
        padding: sizeConfig.padding,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        textAlign: 'center',
        cursor: 'pointer',
      }}
    >
      {/* Avatar container */}
      <motion.div
        variants={imageVariants}
        style={{
          width: sizeConfig.avatarSize,
          height: sizeConfig.avatarSize,
          borderRadius: '50%',
          overflow: 'hidden',
          marginBottom: '1rem',
          border: `3px solid ${effectiveAccentColor}20`,
          boxShadow: `0 0 30px ${effectiveAccentColor}20`,
        }}
      >
        <img
          src={avatarUrl}
          alt={member.name}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
          }}
        />
      </motion.div>

      {/* Name */}
      <h4
        style={{
          fontSize: sizeConfig.nameSize,
          fontWeight: 600,
          color: themeColors.text.primary,
          marginBottom: '0.25rem',
        }}
      >
        {member.name}
      </h4>

      {/* Role */}
      <p
        style={{
          fontSize: sizeConfig.roleSize,
          color: effectiveAccentColor,
          fontWeight: 500,
          marginBottom: member.bio ? '0.75rem' : '1rem',
        }}
      >
        {member.role}
      </p>

      {/* Bio */}
      {member.bio && (
        <p
          style={{
            fontSize: '0.75rem',
            color: themeColors.text.secondary,
            lineHeight: 1.5,
            marginBottom: '1rem',
          }}
        >
          {member.bio}
        </p>
      )}

      {/* Social links */}
      {member.social && (
        <div
          style={{
            display: 'flex',
            gap: '0.75rem',
            marginTop: 'auto',
          }}
        >
          {member.social.linkedin && (
            <motion.a
              href={member.social.linkedin}
              target="_blank"
              rel="noopener noreferrer"
              whileHover={{ scale: 1.2, color: effectiveAccentColor }}
              style={{ color: themeColors.text.muted }}
            >
              {SocialIcons.linkedin}
            </motion.a>
          )}
          {member.social.twitter && (
            <motion.a
              href={member.social.twitter}
              target="_blank"
              rel="noopener noreferrer"
              whileHover={{ scale: 1.2, color: effectiveAccentColor }}
              style={{ color: themeColors.text.muted }}
            >
              {SocialIcons.twitter}
            </motion.a>
          )}
          {member.social.email && (
            <motion.a
              href={`mailto:${member.social.email}`}
              whileHover={{ scale: 1.2, color: effectiveAccentColor }}
              style={{ color: themeColors.text.muted }}
            >
              {SocialIcons.email}
            </motion.a>
          )}
          {member.social.github && (
            <motion.a
              href={member.social.github}
              target="_blank"
              rel="noopener noreferrer"
              whileHover={{ scale: 1.2, color: effectiveAccentColor }}
              style={{ color: themeColors.text.muted }}
            >
              {SocialIcons.github}
            </motion.a>
          )}
        </div>
      )}
    </motion.div>
  )
}

/**
 * TeamGrid Component
 * Grid layout for multiple team members
 */
interface TeamGridProps {
  members: TeamMember[]
  columns?: 2 | 3 | 4
  cardSize?: 'sm' | 'md' | 'lg'
  accentColor?: string
  className?: string
}

export function TeamGrid({
  members,
  columns = 3,
  cardSize = 'md',
  accentColor,
  className = '',
}: TeamGridProps) {
  const themeColors = useColors()
  const effectiveAccentColor = accentColor || themeColors.accent.primary

  return (
    <motion.div
      className={className}
      initial="hidden"
      animate="visible"
      variants={{
        visible: {
          transition: {
            staggerChildren: 0.1,
          },
        },
      }}
      style={{
        display: 'grid',
        gridTemplateColumns: `repeat(${columns}, 1fr)`,
        gap: '2rem',
        justifyItems: 'center',
      }}
    >
      {members.map((member, index) => (
        <TeamCard
          key={member.name}
          member={member}
          size={cardSize}
          accentColor={effectiveAccentColor}
          delay={index * 0.1}
        />
      ))}
    </motion.div>
  )
}
