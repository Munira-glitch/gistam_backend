import enum

class GistType(str, enum.Enum):
    original = "original"
    reply = "reply"
    quote = "quote"
    repost = "repost"

class Visibility(str, enum.Enum):
    public = "public"
    followers = "followers"
    private = "private"

class NotificationType(str, enum.Enum):
    love = "love"
    comment = "comment"
    follow = "follow"
    repost = "repost"
    mention = "mention"
    quote = "quote"

class ConversationType(str, enum.Enum):
    direct = "direct"
    group = "group"

class MessageType(str, enum.Enum):
    text = "text"
    media = "media"
    system = "system"

class MediaType(str, enum.Enum):
    image = "image"
    video = "video"
    gif = "gif"

class ReportStatus(str, enum.Enum):
    pending = "pending"
    reviewed = "reviewed"
    dismissed = "dismissed"
    actioned = "actioned"

class ReportReason(str, enum.Enum):
    spam = "spam"
    harassment = "harassment"
    hate_speech = "hate_speech"
    misinformation = "misinformation"
    nudity = "nudity"
    violence = "violence"
    other = "other"