import Image from 'next/image';

interface BrandLogoProps {
  brand: 'nebius' | 'tavily';
}

export default function BrandLogo({ brand }: BrandLogoProps) {
  if (brand === 'nebius') {
    return <Image src="/branding/nebius-token-factory.svg" alt="Nebius Token Factory"
      width={400} height={226} className="provider-logo nebius-logo" unoptimized />;
  }

  // Frame the supplied logo without modifying or resampling the original image.
  return (
    <svg viewBox="440 464 440 152" width="440" height="152" role="img" aria-label="Tavily"
      className="provider-logo tavily-logo">
      <image href="/branding/tavily-source.png" width="1920" height="1080" />
    </svg>
  );
}
