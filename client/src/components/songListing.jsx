import React from 'react';
import { useState, useEffect } from 'react';
import {
  Button,
  Col,
  Form,
  InputGroup,
  Row,
} from 'react-bootstrap';

import './songListing.css';
import filterSongsByString from './../util/filterString.js';
import {
  addSongToQueue,
  fetchAvailableSongs,
  usingOnlineMode
} from "./../util/requests";

const SongListing = () => {

  const expertModeAvailable = import.meta.env.VITE_EXPERT_MODE_AVAILABLE == "true";
  const [expertModeActive, setExpertModeActive] = useState(false);
  const [relPitch, setRelPitch] = useState(0);
  
  const [onlineMode, setOnlineMode] = useState(true);
  const [availableSongs, setAvailableSongs] = useState([]);
  const [filteredSongs, setFilteredSongs] = useState([]);
  const [filterString, setFilterSting] = useState("");
  const [validURL, setValidURL] = useState(false);
  const [enteredURL, setEnteredURL] = useState("");

  const youtubeUrlRe = new RegExp("https://youtu.be/[a-zA-Z0-9_-]{11}")
  function parseURL(url) {
    setValidURL(youtubeUrlRe.test(url))
  };

  function getCleanURL(url) {
    return url.match(youtubeUrlRe)[0]
  }

  useEffect(() => {
    usingOnlineMode(setOnlineMode);
  }, [])

  useEffect(() => {
    //load all available Songs:
    if (!onlineMode) {
      fetchAvailableSongs(setAvailableSongs, setFilteredSongs);
    }
  }, [onlineMode])

  useEffect(() => {
    if (!onlineMode) {
    setFilteredSongs(filterSongsByString(filterString, availableSongs));
    }
  }, [filterString])
 
  return <Col
    >
      <Row className='mt-3 mb-3'>
        <Col xs={12} md={2} className='mb-auto mt-auto'>
          Search
        </Col>
        <Col xs={12} md={9} className='mb-auto mt-auto'>
          { onlineMode ? 
            <Row>
              Search is disabled because online mode is active, just insert a YouTube Video URL below! :)
            </Row>
          : 
            <Form.Control
              type='text'
              placeholder="Search for songs :)"
              onChange={(e) => setFilterSting(e.target.value)}
            />
          }
        </Col>
        <Col xs={0} md={1}>
          &nbsp;
        </Col>
      </Row>
      { onlineMode ?
        <Row className='p-0 m-0 pb-4'>
          <Col xs={expertModeActive ? 4 : 8} md={expertModeActive ? 8 : 10} className='pl-0 pr-0'>
            <Form.Control
              type='text'
              id="urlField"
              placeholder='Insert YouTube URL to Karaoke Song! :)'
              onChange={(e) => {
                parseURL(e.target.value);
                setEnteredURL(e.target.value);
              }}
            />
          </Col>
          { expertModeActive &&
            <Col xs={expertModeActive ? 4 : 0} md={expertModeActive ? 2 : 0} className='pl-0 pr-0'>
              <Row className='d-flex justify-content-center p-0 m-0'>
                <InputGroup className='p-0 m-0' no-spinners>
                  <Col className='p-0 m-0' xs={7}>
                  < Form.Control
                      style={{ minWidth: '40px'}}
                      type="number"
                      value={relPitch}
                      className="no-spinners"
                    />
                  </Col>
                  <div className="d-flex flex-column p-0 m-0" xs={4}>
                    <Button
                      variant="outline-secondary"
                      size="sm"
                      className="py-0 rounded-top-end"
                      onClick={() => setRelPitch(relPitch + 1)}
                      disabled={relPitch >= 6}
                      style={{ fontSize: '0.8rem', lineHeight: '1.2' }}
                    >
                      +
                    </Button>
                    <Button
                      variant="outline-secondary"
                      size="sm"
                      className="py-0 rounded-bottom-end border-top-0"
                      onClick={() => setRelPitch(relPitch - 1)}
                      disabled={relPitch <= -6}
                      style={{ fontSize: '0.8rem', lineHeight: '1.2' }}
                    >
                      -
                    </Button>
                  </div>

                </InputGroup>
              </Row>
            </Col>
          }
          <Col xs={2} md={2} className='pl-0 pr-0'>
            { validURL ?
              <Button
                variant="outline-success"
                onClick={() => {
                  if (expertModeActive) {
                    addSongToQueue(getCleanURL(enteredURL), relPitch);
                  } else {
                    addSongToQueue(getCleanURL(enteredURL));
                  }
                  
                  setEnteredURL("");
                  document.getElementById('urlField').value="";
                  setValidURL(false);
                }}
              >
                Submit
              </Button>
            :
              <Button variant="outline-danger">
                Invalid URL
              </Button>
            }
          </Col>
        </Row>
      :
        <div class="overflow">
          {filteredSongs.map((song) => {
            return <Row 
                className='d-flex justify-content-center border-top p-1'
              >
                <Col xs={10} className='mt-auto mb-auto'>
                  {song.name}
                </Col>
                <Col xs={2} className='mt-auto mb-auto'>
                  <Button
                    variant='outline-success'
                    onClick={() => {
                      addSongToQueue(song.id);
                    }}
                  >
                    +
                  </Button>
                </Col>
              </Row>
          })}
        </div>
      }
      {onlineMode ? 
        <Row className='d-flex justify-content-center border-top p-2 m-1'>
          <Col className='m-0 p-0' xs={expertModeAvailable ? 8 : 12} md={expertModeAvailable ? 10 : 12}>
            Copy and paste a Youtube URL via the Share Button in YouTube!
          </Col>
          { expertModeAvailable ?
            <Col style={{"fontSize": "small"}}>
              <Form>
                <Form.Check
                  type="switch"
                  id="expertModeSwitch"
                  label="Expert mode"
                  onChange={() => {setExpertModeActive(!expertModeActive); console.log(expertModeActive)}}
                />
              </Form>
            </Col>
          :
            ""
          }
        </Row>    
      :
        <Row className='d-flex justify-content-center border-top p-2 m-1'>
          Press the + Button to add the song to the queue!
        </Row>
      
      }
    </Col>
}

export {SongListing};