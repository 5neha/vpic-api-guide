import React from 'react';
import useBaseUrl from '@docusaurus/useBaseUrl';

export default function Media({name, kind = 'gif', caption, poster}) {
  const src = useBaseUrl(`/media/${name}.${kind}`);
  const posterSrc = useBaseUrl(poster ? `/media/${poster}` : '/media/none.png');
  const isVideo = kind === 'webm' || kind === 'mp4';
  return (
    <figure className="vin-media">
      {isVideo ? (
        <video
          controls
          loop
          muted
          playsInline
          preload="metadata"
          poster={poster ? posterSrc : undefined}
          src={src}
        />
      ) : (
        <img src={src} alt={caption || name} loading="lazy" />
      )}
      {caption ? <figcaption>{caption}</figcaption> : null}
    </figure>
  );
}